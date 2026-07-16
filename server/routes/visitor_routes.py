"""Routes for visitor registration, entry, exit, and reporting."""
import logging
import uuid
from datetime import datetime
from typing import Any, Optional

from email_service import send_entry_email, send_exit_email, send_registration_email
from face_recognition import find_matching_visitor, generate_face_encoding
from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from firebase_config import VISIT_LOGS_COLLECTION, VISITORS_COLLECTION, db, upload_image_to_storage
from pydantic import BaseModel, EmailStr, Field

router = APIRouter()
logger = logging.getLogger("smart_visitor.routes")


class VisitorRegistrationPayload(BaseModel):
    full_name: str = Field(..., min_length=2)
    email: EmailStr
    phone: str = Field(..., min_length=5)
    purpose: str = Field(..., min_length=2)
    person_to_meet: str = Field(..., min_length=2)


class VisitorRecord(BaseModel):
    visitor_id: str
    name: str
    email: EmailStr
    phone: str
    purpose: str
    person_to_meet: str
    face_image_url: Optional[str] = None
    registration_datetime: str


class VisitLogRecord(BaseModel):
    log_id: str
    visitor_id: str
    entry_time: Optional[str] = None
    exit_time: Optional[str] = None
    status: str


class RegisterResponse(BaseModel):
    message: str
    visitor_id: str
    name: str
    registration_datetime: str
    image_path: Optional[str] = None


class EntryResponse(BaseModel):
    message: str
    visitor_name: str
    entry_time: str


class ExitResponse(BaseModel):
    message: str
    visitor_name: str
    exit_time: str


@router.post("/register", response_model=RegisterResponse)
async def register_visitor(
    full_name: str = Form(...),
    email: str = Form(...),
    phone: str = Form(...),
    purpose: str = Form(...),
    person_to_meet: str = Form(...),
    face_image: UploadFile = File(...),
) -> RegisterResponse:
    """Register a new visitor, upload image to Firebase Storage, store record in Firestore, and send email."""
    payload = VisitorRegistrationPayload(
        full_name=full_name,
        email=email,
        phone=phone,
        purpose=purpose,
        person_to_meet=person_to_meet,
    )

    existing = db.collection(VISITORS_COLLECTION).where("email", "==", str(payload.email)).limit(1).get()
    if existing:
        raise HTTPException(status_code=400, detail="This email is already registered.")

    image_bytes = await face_image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Face image is empty. Please upload a valid image.")

    if face_image.content_type and "image" not in face_image.content_type:
        raise HTTPException(status_code=400, detail="Only image files are supported.")

    encoding = generate_face_encoding(image_bytes)
    if encoding is None:
        raise HTTPException(status_code=400, detail="No face detected. Please retake the photo.")

    visitor_id = str(uuid.uuid4())
    registration_time = datetime.utcnow().isoformat()
    
    # Upload image to Firebase Storage
    try:
        image_url = await upload_image_to_storage(visitor_id, image_bytes, face_image.content_type or "image/jpeg")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to upload image: {str(e)}")

    visitor_doc: dict[str, Any] = {
        "visitor_id": visitor_id,
        "name": payload.full_name,
        "email": str(payload.email),
        "phone": payload.phone,
        "purpose": payload.purpose,
        "person_to_meet": payload.person_to_meet,
        "face_image_url": image_url,  # Store Firebase Storage URL
        "face_encoding": encoding,
        "registration_datetime": registration_time,
    }
    db.collection(VISITORS_COLLECTION).document(visitor_id).set(visitor_doc)

    # Send registration email – failure must not affect the HTTP response
    try:
        email_sent = send_registration_email(str(payload.email), payload.full_name, visitor_id)
        if email_sent:
            logger.info(
                "Registration confirmation email sent to <%s> for visitor '%s' (%s)",
                payload.email, payload.full_name, visitor_id,
            )
        else:
            logger.warning(
                "Registration confirmation email could not be sent to <%s>.", payload.email
            )
    except Exception as email_exc:  # pylint: disable=broad-except
        logger.error(
            "Unexpected error sending registration email to <%s>: %s", payload.email, email_exc
        )

    return RegisterResponse(
        message="Registration Successful",
        visitor_id=visitor_id,
        name=payload.full_name,
        registration_datetime=registration_time,
        image_path=image_url,
    )


@router.post("/entry", response_model=EntryResponse)
async def record_entry(face_image: UploadFile = File(...)) -> EntryResponse:
    """Recognize the visitor by face and record an entry log."""
    image_bytes = await face_image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Face image is empty. Please upload a valid image.")

    unknown_encoding = generate_face_encoding(image_bytes)
    if unknown_encoding is None:
        raise HTTPException(status_code=400, detail="No face detected. Please try again.")

    visitors = [doc.to_dict() for doc in db.collection(VISITORS_COLLECTION).stream()]
    matched = find_matching_visitor(unknown_encoding, visitors)
    if matched is None:
        raise HTTPException(status_code=404, detail="Visitor not recognized. Please register first.")

    entry_time = datetime.utcnow().isoformat()
    log_id = str(uuid.uuid4())
    db.collection(VISIT_LOGS_COLLECTION).document(log_id).set(
        {
            "log_id": log_id,
            "visitor_id": matched["visitor_id"],
            "entry_time": entry_time,
            "exit_time": None,
            "status": "inside",
        }
    )

    logger.info(
        "Entry recorded for visitor '%s' (%s) at %s",
        matched["name"], matched["visitor_id"], entry_time,
    )

    # Send entry notification email – failure must not affect the HTTP response
    try:
        email_sent = send_entry_email(matched["email"], matched["name"], entry_time)
        if email_sent:
            logger.info(
                "Entry notification email sent to <%s> for visitor '%s'",
                matched["email"], matched["name"],
            )
        else:
            logger.warning(
                "Entry notification email could not be sent to <%s>.", matched["email"]
            )
    except Exception as email_exc:  # pylint: disable=broad-except
        logger.error(
            "Unexpected error sending entry email to <%s>: %s", matched["email"], email_exc
        )

    return EntryResponse(message="Entry Recorded Successfully", visitor_name=matched["name"], entry_time=entry_time)


@router.post("/exit", response_model=ExitResponse)
async def record_exit(face_image: UploadFile = File(...)) -> ExitResponse:
    """Recognize the visitor by face and close the latest active visit log."""
    image_bytes = await face_image.read()
    if not image_bytes:
        raise HTTPException(status_code=400, detail="Face image is empty. Please upload a valid image.")

    unknown_encoding = generate_face_encoding(image_bytes)
    if unknown_encoding is None:
        raise HTTPException(status_code=400, detail="No face detected. Please try again.")

    visitors = [doc.to_dict() for doc in db.collection(VISITORS_COLLECTION).stream()]
    matched = find_matching_visitor(unknown_encoding, visitors)
    if matched is None:
        raise HTTPException(status_code=404, detail="Visitor not recognized.")

    open_logs = (
        db.collection(VISIT_LOGS_COLLECTION)
        .where("visitor_id", "==", matched["visitor_id"])
        .where("status", "==", "inside")
        .limit(1)
        .get()
    )
    if not open_logs:
        raise HTTPException(status_code=400, detail="No active entry found for this visitor.")

    exit_time = datetime.utcnow().isoformat()
    log_doc = open_logs[0]
    log_doc.reference.update({"exit_time": exit_time, "status": "exited"})

    logger.info(
        "Exit recorded for visitor '%s' (%s) at %s",
        matched["name"], matched["visitor_id"], exit_time,
    )

    # Send exit notification email – failure must not affect the HTTP response
    try:
        email_sent = send_exit_email(matched["email"], matched["name"], exit_time)
        if email_sent:
            logger.info(
                "Exit notification email sent to <%s> for visitor '%s'",
                matched["email"], matched["name"],
            )
        else:
            logger.warning(
                "Exit notification email could not be sent to <%s>.", matched["email"]
            )
    except Exception as email_exc:  # pylint: disable=broad-except
        logger.error(
            "Unexpected error sending exit email to <%s>: %s", matched["email"], email_exc
        )

    return ExitResponse(message="Exit Recorded Successfully", visitor_name=matched["name"], exit_time=exit_time)


@router.get("/visitors", response_model=list[VisitorRecord])
async def get_visitors(search: str = "") -> list[VisitorRecord]:
    """Return the visitor list, optionally filtered by name or email."""
    visitors = [doc.to_dict() for doc in db.collection(VISITORS_COLLECTION).stream()]
    for visitor in visitors:
        visitor.pop("face_encoding", None)

    if search:
        search_term = search.lower()
        visitors = [
            visitor
            for visitor in visitors
            if search_term in visitor.get("name", "").lower() or search_term in visitor.get("email", "").lower()
        ]

    visitors.sort(key=lambda item: item.get("registration_datetime", ""), reverse=True)
    return [VisitorRecord(**visitor) for visitor in visitors]


@router.get("/visitlogs", response_model=list[VisitLogRecord])
async def get_visit_logs() -> list[VisitLogRecord]:
    """Return all visit logs."""
    logs = [doc.to_dict() for doc in db.collection(VISIT_LOGS_COLLECTION).stream()]
    logs.sort(key=lambda item: item.get("entry_time", ""), reverse=True)
    return [VisitLogRecord(**log_entry) for log_entry in logs]


@router.delete("/visitor/{visitor_id}")
async def delete_visitor(visitor_id: str) -> dict[str, str]:
    """Delete a visitor record."""
    doc_ref = db.collection(VISITORS_COLLECTION).document(visitor_id)
    if not doc_ref.get().exists:
        raise HTTPException(status_code=404, detail="Visitor not found.")
    doc_ref.delete()
    return {"message": "Visitor record deleted successfully."}

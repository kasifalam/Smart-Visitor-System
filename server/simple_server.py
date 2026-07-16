from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

app = FastAPI(title="Smart Visitor Demo API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

visitors = []
logs = []


class RegisterPayload(BaseModel):
    full_name: str
    email: str
    phone: str
    purpose: str
    person_to_meet: str


@app.get("/")
async def root():
    return {"status": "ok", "message": "Smart Visitor Management System API is running."}


@app.post("/register")
async def register(payload: RegisterPayload):
    visitor = {
        "visitor_id": f"demo-{len(visitors) + 1}",
        "name": payload.full_name,
        "email": payload.email,
        "phone": payload.phone,
        "purpose": payload.purpose,
        "person_to_meet": payload.person_to_meet,
        "face_image_url": "https://placehold.co/120x120/png",
        "registration_datetime": "2026-01-01T00:00:00",
    }
    visitors.append(visitor)
    return {"message": "Registration Successful", "visitor_id": visitor["visitor_id"], "name": payload.full_name, "registration_datetime": visitor["registration_datetime"]}


@app.post("/entry")
async def entry():
    logs.append({"visitor_id": visitors[-1]["visitor_id"], "entry_time": "2026-01-01T00:01:00", "exit_time": None, "status": "inside"})
    return {"message": "Entry Recorded Successfully", "visitor_name": visitors[-1]["name"], "entry_time": "2026-01-01T00:01:00"}


@app.post("/exit")
async def exit_endpoint():
    if logs:
        logs[-1]["exit_time"] = "2026-01-01T00:02:00"
        logs[-1]["status"] = "exited"
    return {"message": "Exit Recorded Successfully", "visitor_name": visitors[-1]["name"], "exit_time": "2026-01-01T00:02:00"}


@app.get("/visitors")
async def get_visitors():
    return visitors


@app.get("/visitlogs")
async def get_visit_logs():
    return logs


@app.post("/login")
async def login(payload: dict):
    if payload.get("id_token"):
        return {"message": "Login successful", "uid": "demo-admin", "email": "admin@example.com"}
    return {"detail": "Invalid or expired login token."}

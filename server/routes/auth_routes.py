"""Authentication routes for admin login using Firebase ID tokens."""
from typing import Optional

from fastapi import APIRouter, HTTPException
from firebase_admin import auth as firebase_auth
from pydantic import BaseModel, EmailStr, Field

router = APIRouter()


class LoginRequest(BaseModel):
    id_token: str = Field(..., min_length=10, description="Firebase ID token from the client")


class LoginResponse(BaseModel):
    message: str
    uid: str
    email: EmailStr
    display_name: Optional[str] = None


@router.post("/login", response_model=LoginResponse)
async def login(payload: LoginRequest) -> LoginResponse:
    """Verify a Firebase ID token and return the authenticated admin profile."""
    try:
        decoded_token = firebase_auth.verify_id_token(payload.id_token)
        return LoginResponse(
            message="Login successful",
            uid=decoded_token.get("uid", ""),
            email=decoded_token.get("email", ""),
            display_name=decoded_token.get("name") or decoded_token.get("display_name"),
        )
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Invalid or expired login token.") from exc

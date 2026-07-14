from pydantic import BaseModel, EmailStr
from datetime import datetime
from typing import Optional


class StudentCreate(BaseModel):
    email: str
    password: str
    full_name: str


class LoginRequest(BaseModel):
    email: str
    password: str


class StudentResponse(BaseModel):
    id: int
    email: str
    full_name: str
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_at: datetime


class FaceRegisterRequest(BaseModel):
    image: str  # Base64 encoded image


class FaceRegisterResponse(BaseModel):
    success: bool
    message: str
    face_id: Optional[int] = None


class FaceStatusResponse(BaseModel):
    has_face_registered: bool
    registration_date: Optional[datetime] = None


class VerifyRequest(BaseModel):
    image: str  # Base64 encoded image


class VerifyResponse(BaseModel):
    verified: bool
    similarity: float
    threshold: float
    liveness_passed: bool
    message: str


class VerificationLogResponse(BaseModel):
    id: int
    similarity_score: float
    is_verified: bool
    created_at: datetime

    class Config:
        from_attributes = True


class LectureAccessResponse(BaseModel):
    access_granted: bool
    lecture_id: int
    message: str
    similarity: Optional[float] = None

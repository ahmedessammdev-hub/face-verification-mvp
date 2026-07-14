import json
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.database import get_db, Student, FaceEmbedding, VerificationLog
from app.models.schemas import (
    FaceRegisterRequest,
    FaceRegisterResponse,
    FaceStatusResponse,
    VerifyRequest,
    VerifyResponse
)
from app.utils.security import get_current_user
from app.ai.face_service import face_ai_service
from app.config import settings

router = APIRouter(prefix="/api/face", tags=["Face Verification"])


@router.post("/register", response_model=FaceRegisterResponse)
def register_face(
    request: FaceRegisterRequest,
    current_user: Student = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    existing = db.query(FaceEmbedding).filter(
        FaceEmbedding.student_id == current_user.id,
        FaceEmbedding.is_active == True
    ).first()

    image = face_ai_service.decode_image(request.image)

    embedding = face_ai_service.generate_embedding(image)
    if embedding is None:
        return FaceRegisterResponse(
            success=False,
            message="Could not detect face. Please ensure your face is clearly visible and well-lit."
        )

    embedding_json = json.dumps(embedding)

    if existing:
        existing.embedding = embedding_json
        existing.created_at = datetime.utcnow()
        db.commit()
        db.refresh(existing)
        face_id = existing.id
    else:
        new_embedding = FaceEmbedding(
            student_id=current_user.id,
            embedding=embedding_json
        )
        db.add(new_embedding)
        db.commit()
        db.refresh(new_embedding)
        face_id = new_embedding.id

    return FaceRegisterResponse(
        success=True,
        message="Face registered successfully",
        face_id=face_id
    )


@router.get("/status", response_model=FaceStatusResponse)
def get_face_status(
    current_user: Student = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    face = db.query(FaceEmbedding).filter(
        FaceEmbedding.student_id == current_user.id,
        FaceEmbedding.is_active == True
    ).first()

    return FaceStatusResponse(
        has_face_registered=face is not None,
        registration_date=face.created_at if face else None
    )


@router.post("/verify", response_model=VerifyResponse)
def verify_face(
    request: VerifyRequest,
    request_obj: Request,
    current_user: Student = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    face = db.query(FaceEmbedding).filter(
        FaceEmbedding.student_id == current_user.id,
        FaceEmbedding.is_active == True
    ).first()

    if not face:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="No face registered. Please register your face first."
        )

    stored_embedding = json.loads(face.embedding)

    result = face_ai_service.verify_face(
        image_base64=request.image,
        stored_embedding=stored_embedding,
        threshold=settings.FACE_VERIFICATION_THRESHOLD
    )

    log = VerificationLog(
        student_id=current_user.id,
        similarity_score=result["similarity"],
        is_verified=result["verified"],
        ip_address=request_obj.client.host,
        user_agent=str(request_obj.headers.get("user-agent", ""))
    )
    db.add(log)
    db.commit()

    return VerifyResponse(**result)


@router.get("/verification-history")
def get_verification_history(
    current_user: Student = Depends(get_current_user),
    db: Session = Depends(get_db),
    limit: int = 10
):
    logs = db.query(VerificationLog).filter(
        VerificationLog.student_id == current_user.id
    ).order_by(
        VerificationLog.created_at.desc()
    ).limit(limit).all()

    return [
        {
            "id": log.id,
            "similarity_score": log.similarity_score,
            "is_verified": log.is_verified,
            "created_at": log.created_at
        }
        for log in logs
    ]

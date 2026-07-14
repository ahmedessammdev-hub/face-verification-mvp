import json
from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from datetime import datetime

from app.models.database import get_db, Student, FaceEmbedding, VerificationLog
from app.models.schemas import VerifyRequest, LectureAccessResponse
from app.utils.security import get_current_user
from app.ai.face_service import face_ai_service
from app.config import settings

router = APIRouter(prefix="/api/lectures", tags=["Lectures"])


LECTURES_DB = {
    1: {"id": 1, "title": "Introduction to Python", "video_url": "/videos/python-intro.mp4"},
    2: {"id": 2, "title": "Data Structures in Python", "video_url": "/videos/data-structures.mp4"},
    3: {"id": 3, "title": "Object-Oriented Programming", "video_url": "/videos/oop.mp4"},
    4: {"id": 4, "title": "Web Development with FastAPI", "video_url": "/videos/fastapi.mp4"},
    5: {"id": 5, "title": "Machine Learning Basics", "video_url": "/videos/ml-basics.mp4"},
}


@router.get("/", response_model=list)
def list_lectures():
    return list(LECTURES_DB.values())


@router.get("/{lecture_id}")
def get_lecture(lecture_id: int):
    if lecture_id not in LECTURES_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lecture not found"
        )
    return LECTURES_DB[lecture_id]


@router.post("/{lecture_id}/access", response_model=LectureAccessResponse)
def access_lecture(
    lecture_id: int,
    request: VerifyRequest,
    request_obj: Request,
    current_user: Student = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    if lecture_id not in LECTURES_DB:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Lecture not found"
        )

    face = db.query(FaceEmbedding).filter(
        FaceEmbedding.student_id == current_user.id,
        FaceEmbedding.is_active == True
    ).first()

    if not face:
        return LectureAccessResponse(
            access_granted=False,
            lecture_id=lecture_id,
            message="No face registered. Please register your face first."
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

    if result["verified"]:
        return LectureAccessResponse(
            access_granted=True,
            lecture_id=lecture_id,
            message="Access granted",
            similarity=result["similarity"]
        )
    else:
        return LectureAccessResponse(
            access_granted=False,
            lecture_id=lecture_id,
            message=result["message"],
            similarity=result["similarity"]
        )

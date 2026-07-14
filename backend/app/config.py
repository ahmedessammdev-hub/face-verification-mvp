from pydantic_settings import BaseSettings
from pathlib import Path
import os

BASE_DIR = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    APP_NAME: str = "Face Verification MVP"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    DATABASE_URL: str = f"sqlite:///{os.path.join(BASE_DIR, 'database', 'face_verification.db')}"

    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

    FACE_VERIFICATION_THRESHOLD: float = 0.68
    FACE_DETECTION_CONFIDENCE: float = 0.9
    LIVENESS_CHECK_ENABLED: bool = False  # Set to True in production
    LIVENESS_CONFIDENCE_THRESHOLD: float = 0.5

    CORS_ORIGINS: list = ["http://localhost:3000", "http://127.0.0.1:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

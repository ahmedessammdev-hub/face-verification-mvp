import cv2
import numpy as np
import base64
from io import BytesIO
from PIL import Image
from deepface import DeepFace
from typing import Tuple, Optional
import logging
from app.config import settings

logger = logging.getLogger(__name__)


class FaceAIService:
    def __init__(self):
        self.detection_model = "retinaface"
        self.embedding_model = "ArcFace"
        self.enforce_detection = True
        self.liveness_enabled = settings.LIVENESS_CHECK_ENABLED
        self.liveness_threshold = settings.LIVENESS_CONFIDENCE_THRESHOLD

    def decode_image(self, image_base64: str) -> np.ndarray:
        """Decode base64 image to numpy array."""
        if "," in image_base64:
            image_base64 = image_base64.split(",")[1]

        image_bytes = base64.b64decode(image_base64)
        image = Image.open(BytesIO(image_bytes)).convert("RGB")
        return np.array(image)

    def detect_and_extract_face(self, image: np.ndarray) -> Optional[np.ndarray]:
        """Detect face and return aligned face image."""
        try:
            face_objs = DeepFace.extract_faces(
                img_path=image,
                detector_backend=self.detection_model,
                enforce_detection=self.enforce_detection
            )

            if not face_objs:
                return None

            face_obj = face_objs[0]
            if face_obj["confidence"] < 0.9:
                return None

            facial_area = face_obj["facial_area"]
            y = facial_area["y"]
            h = facial_area["h"]
            x = facial_area["x"]
            w = facial_area["w"]

            face_img = image[max(0, y):min(y + h, image.shape[0]),
                           max(0, x):min(x + w, image.shape[1])]

            return face_img

        except Exception as e:
            logger.error(f"Face detection failed: {e}")
            return None

    def generate_embedding(self, image: np.ndarray) -> Optional[list]:
        """Generate face embedding from image."""
        try:
            embedding_objs = DeepFace.represent(
                img_path=image,
                detector_backend=self.detection_model,
                model_name=self.embedding_model,
                enforce_detection=self.enforce_detection
            )

            if not embedding_objs:
                return None

            return embedding_objs[0]["embedding"]

        except Exception as e:
            logger.error(f"Embedding generation failed: {e}")
            return None

    def check_liveness(self, image: np.ndarray) -> Tuple[bool, float]:
        """Check if face is real (anti-spoofing)."""
        if not self.liveness_enabled:
            logger.info("Liveness check disabled - passing by default")
            return True, 1.0

        try:
            face_objs = DeepFace.extract_faces(
                img_path=image,
                detector_backend=self.detection_model,
                anti_spoofing=True,
                enforce_detection=self.enforce_detection
            )

            if not face_objs:
                logger.warning("No face detected for liveness check")
                return False, 0.0

            face_obj = face_objs[0]
            is_real = face_obj.get("is_real", False)
            confidence = face_obj.get("score", 0.0)

            logger.info(f"Liveness check: is_real={is_real}, confidence={confidence}")

            if confidence >= self.liveness_threshold:
                return True, confidence
            else:
                return False, confidence

        except Exception as e:
            logger.error(f"Liveness check error: {e}")
            return True, 0.5  # Pass on error to not block user

    def calculate_similarity(self, embedding1: list, embedding2: list) -> float:
        """Calculate cosine similarity between two embeddings."""
        try:
            vec1 = np.array(embedding1)
            vec2 = np.array(embedding2)

            dot_product = np.dot(vec1, vec2)
            norm1 = np.linalg.norm(vec1)
            norm2 = np.linalg.norm(vec2)

            similarity = dot_product / (norm1 * norm2)
            return float(similarity)

        except Exception as e:
            logger.error(f"Similarity calculation failed: {e}")
            return 0.0

    def verify_face(
        self,
        image_base64: str,
        stored_embedding: list,
        threshold: float = 0.68
    ) -> dict:
        """Complete face verification pipeline."""
        image = self.decode_image(image_base64)

        liveness_passed, liveness_score = self.check_liveness(image)
        if not liveness_passed:
            return {
                "verified": False,
                "similarity": 0.0,
                "threshold": threshold,
                "liveness_passed": False,
                "message": "Liveness check failed - possible spoofing attempt"
            }

        current_embedding = self.generate_embedding(image)
        if current_embedding is None:
            return {
                "verified": False,
                "similarity": 0.0,
                "threshold": threshold,
                "liveness_passed": True,
                "message": "Could not detect face clearly"
            }

        similarity = self.calculate_similarity(stored_embedding, current_embedding)
        verified = similarity >= threshold

        message = "Identity verified successfully" if verified else "Identity verification failed"

        return {
            "verified": verified,
            "similarity": round(similarity, 4),
            "threshold": threshold,
            "liveness_passed": True,
            "message": message
        }


face_ai_service = FaceAIService()

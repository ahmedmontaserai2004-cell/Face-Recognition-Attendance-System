
import numpy as np

from src.face_recognition.insightface_engine import InsightFaceEngine
from src.face_recognition.face_matcher import FaceMatcher

from src.database.crud import get_all_face_embeddings
from src.database.models import Student


class RecognitionService:

    def __init__(self, threshold=0.6):

        self.engine = InsightFaceEngine()
        self.matcher = FaceMatcher()
        self.threshold = threshold

    def recognize(self, db, image):

        # Extract face embeddings from image
        embeddings = self.engine.get_embeddings(image)

        if len(embeddings) == 0:
            return {
                "status": "no_face",
                "student_id": None,
                "similarity": None
            }

        if len(embeddings) > 1:
            return {
                "status": "multiple_faces",
                "student_id": None,
                "similarity": None
            }

        query_embedding = embeddings[0]

        # Load registered face embeddings
        database_embeddings = get_all_face_embeddings(db)

        if not database_embeddings:
            return {
                "status": "no_registered_faces",
                "student_id": None,
                "similarity": None
            }

        best_similarity = -1.0
        best_student_id = None

        # Compare query with database embeddings
        for record in database_embeddings:

            similarity = self.matcher.compare(
                query_embedding,
                record["embedding"]
            )

            if similarity > best_similarity:
                best_similarity = similarity
                best_student_id = record["student_id"]

        # Unknown person rejection
        if best_similarity < self.threshold:
            return {
                "status": "unknown",
                "student_id": None,
                "similarity": best_similarity
            }

        # Get student information
        student = db.query(Student).filter(
            Student.id == best_student_id,
            Student.is_active == True
        ).first()

        if student is None:
            return {
                "status": "unknown",
                "student_id": None,
                "similarity": best_similarity
            }

        return {
            "status": "recognized",
            "student_id": student.id,
            "student_code": student.student_code,
            "student_name": student.full_name,
            "similarity": best_similarity
        }

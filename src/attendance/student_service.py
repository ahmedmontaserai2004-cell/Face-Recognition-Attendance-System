
from src.database.crud import (
    create_student,
    get_student_by_id,
    update_student,
    create_face_embedding
)

from src.face_recognition.insightface_engine import InsightFaceEngine


class StudentService:

    def __init__(self, face_engine=None):
        self.face_engine = face_engine or InsightFaceEngine()

    # ==========================================
    # INTERNAL HELPERS
    # ==========================================

    def _extract_embeddings_from_images(self, images):
        """
        Extract exactly one face embedding from each image.
        Returns a list of embeddings.
        """

        if not images:
            raise ValueError("At least one face image is required")

        embeddings = []

        for index, image in enumerate(images, start=1):

            if image is None:
                raise ValueError(
                    f"Image {index} is empty or invalid"
                )

            detected_embeddings = self.face_engine.get_embeddings(image)

            if len(detected_embeddings) == 0:
                raise ValueError(
                    f"no_face: No face detected in image {index}"
                )

            if len(detected_embeddings) > 1:
                raise ValueError(
                    f"multiple_faces: Multiple faces detected in image {index}"
                )

            embeddings.append(detected_embeddings[0])

        return embeddings

    # ==========================================
    # STUDENT OPERATIONS
    # ==========================================

    def add_student(
        self,
        db,
        student_code,
        full_name,
        email=None,
        department=None,
        level=None
    ):

        try:
            student = create_student(
                db=db,
                student_code=student_code,
                full_name=full_name,
                email=email,
                department=department,
                level=level
            )

            return {
                "status": "created",
                "message": "Student created successfully",
                "student": student
            }

        except Exception:
            db.rollback()
            raise

    def update_student_info(
        self,
        db,
        student_id,
        **kwargs
    ):

        student = get_student_by_id(db, student_id)

        if student is None:
            return {
                "status": "not_found",
                "message": "Student not found"
            }

        try:
            student = update_student(
                db,
                student_id,
                **kwargs
            )

            return {
                "status": "updated",
                "message": "Student information updated successfully",
                "student": student
            }

        except Exception:
            db.rollback()
            raise

    def deactivate_student(self, db, student_id):

        student = get_student_by_id(db, student_id)

        if student is None:
            return {
                "status": "not_found",
                "message": "Student not found"
            }

        if not student.is_active:
            return {
                "status": "already_inactive",
                "message": "Student is already inactive"
            }

        try:
            student = update_student(
                db,
                student_id,
                is_active=False
            )

            return {
                "status": "deactivated",
                "message": "Student deactivated successfully",
                "student": student
            }

        except Exception:
            db.rollback()
            raise

    def activate_student(self, db, student_id):

        student = get_student_by_id(db, student_id)

        if student is None:
            return {
                "status": "not_found",
                "message": "Student not found"
            }

        if student.is_active:
            return {
                "status": "already_active",
                "message": "Student is already active"
            }

        try:
            student = update_student(
                db,
                student_id,
                is_active=True
            )

            return {
                "status": "activated",
                "message": "Student activated successfully",
                "student": student
            }

        except Exception:
            db.rollback()
            raise

    # ==========================================
    # REGISTER FACE FOR EXISTING STUDENT
    # ==========================================

    def register_faces(self, db, student_id, images):

        student = get_student_by_id(db, student_id)

        if student is None:
            return {
                "status": "not_found",
                "message": "Student not found"
            }

        if not student.is_active:
            return {
                "status": "inactive",
                "message": "Cannot register face for inactive student"
            }

        try:
            # Extract all embeddings before database changes
            embeddings = self._extract_embeddings_from_images(images)

            embedding_records = []

            for embedding in embeddings:
                record = create_face_embedding(
                    db=db,
                    student_id=student_id,
                    embedding=embedding,
                    commit=False
                )

                embedding_records.append(record)

            # Commit all embeddings together
            db.commit()

            for record in embedding_records:
                db.refresh(record)

            return {
                "status": "registered",
                "message": "Face images registered successfully",
                "student_id": student_id,
                "registered_count": len(embedding_records),
                "embedding_ids": [
                    record.id for record in embedding_records
                ],
                "embedding_id": embedding_records[0].id
            }

        except ValueError as error:
            db.rollback()

            error_message = str(error)

            if error_message.startswith("no_face:"):
                return {
                    "status": "no_face",
                    "message": error_message
                }

            if error_message.startswith("multiple_faces:"):
                return {
                    "status": "multiple_faces",
                    "message": error_message
                }

            return {
                "status": "error",
                "message": error_message
            }

        except Exception:
            db.rollback()
            raise

    # ==========================================
    # BACKWARD COMPATIBILITY
    # ==========================================

    def register_face(self, db, student_id, image):

        result = self.register_faces(
            db=db,
            student_id=student_id,
            images=[image]
        )

        return result

    # ==========================================
    # CREATE STUDENT + REGISTER MULTIPLE FACES
    # ==========================================

    def register_student_with_faces(
        self,
        db,
        student_code,
        full_name,
        images,
        email=None,
        department=None,
        level=None
    ):

        try:
            # Step 1: Extract embeddings from all images
            # before creating the student in the database.
            embeddings = self._extract_embeddings_from_images(images)

            # Step 2: Create student without committing
            student = create_student(
                db=db,
                student_code=student_code,
                full_name=full_name,
                email=email,
                department=department,
                level=level,
                commit=False
            )

            # Step 3: Save all embeddings without committing
            embedding_records = []

            for embedding in embeddings:
                record = create_face_embedding(
                    db=db,
                    student_id=student.id,
                    embedding=embedding,
                    commit=False
                )

                embedding_records.append(record)

            # Step 4: Commit student and all embeddings together
            db.commit()

            db.refresh(student)

            for record in embedding_records:
                db.refresh(record)

            return {
                "status": "created",
                "message": "Student and face images registered successfully",
                "student": student,
                "student_id": student.id,
                "registered_count": len(embedding_records),
                "embedding_ids": [
                    record.id for record in embedding_records
                ]
            }

        except ValueError as error:
            db.rollback()

            error_message = str(error)

            if error_message.startswith("no_face:"):
                return {
                    "status": "no_face",
                    "message": error_message
                }

            if error_message.startswith("multiple_faces:"):
                return {
                    "status": "multiple_faces",
                    "message": error_message
                }

            return {
                "status": "error",
                "message": error_message
            }

        except Exception:
            db.rollback()
            raise

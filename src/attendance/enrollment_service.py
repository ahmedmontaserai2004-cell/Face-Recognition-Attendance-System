
from src.database.crud import (
    enroll_student,
    get_lecture_enrollments,
    get_student_enrollments,
    remove_student_enrollment
)

from src.database.crud import (
    get_student_by_id,
    get_lecture_by_id
)


class EnrollmentService:

    # ==========================================
    # ENROLL STUDENT IN LECTURE
    # ==========================================

    def enroll(self, db, student_id, lecture_id):

        # Check student
        student = get_student_by_id(db, student_id)

        if student is None:
            return {
                "status": "student_not_found",
                "message": "Student does not exist."
            }

        if not student.is_active:
            return {
                "status": "student_inactive",
                "message": "Cannot enroll an inactive student."
            }

        # Check lecture
        lecture = get_lecture_by_id(db, lecture_id)

        if lecture is None:
            return {
                "status": "lecture_not_found",
                "message": "Lecture does not exist."
            }

        if not lecture.is_active:
            return {
                "status": "lecture_inactive",
                "message": "Cannot enroll in an inactive lecture."
            }

        # Create enrollment
        enrollment = enroll_student(
            db=db,
            student_id=student_id,
            lecture_id=lecture_id
        )

        return {
            "status": "enrolled",
            "message": "Student enrolled successfully.",
            "enrollment_id": enrollment.id,
            "student_id": student_id,
            "lecture_id": lecture_id
        }

    # ==========================================
    # GET LECTURE STUDENTS
    # ==========================================

    def get_enrolled_students(self, db, lecture_id):

        lecture = get_lecture_by_id(db, lecture_id)

        if lecture is None:
            return {
                "status": "lecture_not_found",
                "students": []
            }

        enrollments = get_lecture_enrollments(
            db,
            lecture_id
        )

        students = []

        for enrollment in enrollments:

            student = enrollment.student

            students.append({
                "student_id": student.id,
                "student_code": student.student_code,
                "full_name": student.full_name,
                "is_active": student.is_active
            })

        return {
            "status": "success",
            "lecture_id": lecture_id,
            "total_students": len(students),
            "students": students
        }

    # ==========================================
    # GET STUDENT LECTURES
    # ==========================================

    def get_student_lectures(self, db, student_id):

        student = get_student_by_id(db, student_id)

        if student is None:
            return {
                "status": "student_not_found",
                "lectures": []
            }

        enrollments = get_student_enrollments(
            db,
            student_id
        )

        lectures = []

        for enrollment in enrollments:

            lecture = enrollment.lecture

            lectures.append({
                "lecture_id": lecture.id,
                "lecture_name": lecture.lecture_name,
                "course_name": lecture.course_name,
                "lecture_date": lecture.lecture_date,
                "is_active": lecture.is_active
            })

        return {
            "status": "success",
            "student_id": student_id,
            "total_lectures": len(lectures),
            "lectures": lectures
        }

    # ==========================================
    # REMOVE STUDENT FROM LECTURE
    # ==========================================

    def remove_enrollment(self, db, student_id, lecture_id):

        student = get_student_by_id(db, student_id)

        if student is None:
            return {
                "status": "student_not_found",
                "message": "Student does not exist."
            }

        lecture = get_lecture_by_id(db, lecture_id)

        if lecture is None:
            return {
                "status": "lecture_not_found",
                "message": "Lecture does not exist."
            }

        removed = remove_student_enrollment(
            db=db,
            student_id=student_id,
            lecture_id=lecture_id
        )

        if not removed:
            return {
                "status": "not_removed",
                "message": "Enrollment could not be removed."
            }

        return {
            "status": "removed",
            "message": "Student removed from lecture successfully."
        }

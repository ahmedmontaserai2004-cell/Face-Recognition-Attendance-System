
from src.database.crud import (
    enroll_student,
    get_lecture_enrollments,
    get_student_enrollments,
    remove_student_enrollment,
    get_student_by_id,
    get_lecture_by_id,
    get_schedule_by_id,
    enroll_student_in_schedule,
    get_schedule_enrollments,
    remove_schedule_enrollment as crud_remove_schedule_enrollment
)


class EnrollmentService:

    # ==========================================
    # ENROLL STUDENT IN LECTURE
    # ==========================================

    def enroll(self, db, student_id, lecture_id):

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

        enrollments = get_lecture_enrollments(db, lecture_id)

        students = [
            {
                "student_id": e.student.id,
                "student_code": e.student.student_code,
                "full_name": e.student.full_name,
                "is_active": e.student.is_active
            }
            for e in enrollments
        ]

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

        enrollments = get_student_enrollments(db, student_id)

        lectures = [
            {
                "lecture_id": e.lecture.id,
                "lecture_name": e.lecture.lecture_name,
                "course_name": e.lecture.course_name,
                "lecture_date": e.lecture.lecture_date,
                "is_active": e.lecture.is_active
            }
            for e in enrollments
        ]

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

        if get_student_by_id(db, student_id) is None:
            return {
                "status": "student_not_found",
                "message": "Student does not exist."
            }

        if get_lecture_by_id(db, lecture_id) is None:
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

    # ==========================================
    # ENROLL STUDENT IN WEEKLY SCHEDULE
    # ==========================================

    def enroll_in_schedule(self, db, student_id, schedule_id):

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

        schedule = get_schedule_by_id(db, schedule_id)

        if schedule is None:
            return {
                "status": "schedule_not_found",
                "message": "Schedule does not exist."
            }

        if not schedule.is_active:
            return {
                "status": "schedule_inactive",
                "message": "Cannot enroll in an inactive schedule."
            }

        enrollment = enroll_student_in_schedule(
            db=db,
            student_id=student_id,
            schedule_id=schedule_id
        )

        return {
            "status": "enrolled",
            "message": "Student enrolled successfully.",
            "enrollment_id": enrollment.id,
            "student_id": student_id,
            "schedule_id": schedule_id
        }

    # ==========================================
    # GET SCHEDULE STUDENTS
    # ==========================================

    def get_schedule_students(self, db, schedule_id):

        schedule = get_schedule_by_id(db, schedule_id)

        if schedule is None:
            return {
                "status": "schedule_not_found",
                "students": []
            }

        enrollments = get_schedule_enrollments(db, schedule_id)

        students = [
            {
                "student_id": e.student.id,
                "student_code": e.student.student_code,
                "full_name": e.student.full_name,
                "enrolled_at": e.enrolled_at,
                "is_active": e.student.is_active
            }
            for e in enrollments
        ]

        return {
            "status": "success",
            "schedule_id": schedule_id,
            "total_students": len(students),
            "students": students
        }

    # ==========================================
    # REMOVE STUDENT FROM WEEKLY SCHEDULE
    # ==========================================

    def remove_schedule_enrollment(self, db, student_id, schedule_id):

        if get_student_by_id(db, student_id) is None:
            return {
                "status": "student_not_found",
                "message": "Student does not exist."
            }

        if get_schedule_by_id(db, schedule_id) is None:
            return {
                "status": "schedule_not_found",
                "message": "Schedule does not exist."
            }

        removed = crud_remove_schedule_enrollment(
            db=db,
            student_id=student_id,
            schedule_id=schedule_id
        )

        if not removed:
            return {
                "status": "not_removed",
                "message": "Enrollment could not be removed. Check attendance records."
            }

        return {
            "status": "removed",
            "message": "Student removed from schedule successfully."
        }

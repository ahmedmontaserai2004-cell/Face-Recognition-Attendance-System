
from datetime import datetime

from src.database.crud import (
    get_student_by_id,
    get_lecture_by_id,
    get_attendance_by_student_and_lecture,
    record_attendance,
    finalize_lecture_attendance
)

from src.database.models import LectureEnrollment


class AttendanceService:

    # ==========================================
    # CHECK LECTURE SCHEDULE
    # ==========================================

    def check_lecture_time(self, lecture):

        now = datetime.now()

        start_datetime = datetime.combine(
            lecture.lecture_date,
            lecture.start_time
        )

        end_datetime = datetime.combine(
            lecture.lecture_date,
            lecture.end_time
        )

        if now < start_datetime:
            return {
                "status": "lecture_not_started",
                "message": "Lecture has not started yet."
            }

        if now >= end_datetime:
            return {
                "status": "lecture_ended",
                "message": "Lecture time has ended."
            }

        return {
            "status": "valid",
            "message": "Lecture is currently running."
        }

    # ==========================================
    # MARK STUDENT PRESENT
    # ==========================================

    def mark_present(self, db, recognition_result, lecture_id):

        # 1. Check recognition
        if recognition_result.get("status") != "recognized":
            return {
                "status": "recognition_failed",
                "message": "Student was not recognized.",
                "attendance": None
            }

        student_id = recognition_result.get("student_id")

        if student_id is None:
            return {
                "status": "invalid_student",
                "message": "Student ID is missing.",
                "attendance": None
            }

        # 2. Check student
        student = get_student_by_id(db, student_id)

        if student is None or not student.is_active:
            return {
                "status": "student_not_active",
                "message": "Student does not exist or is inactive.",
                "attendance": None
            }

        # 3. Check lecture
        lecture = get_lecture_by_id(db, lecture_id)

        if lecture is None:
            return {
                "status": "lecture_not_found",
                "message": "Lecture does not exist.",
                "attendance": None
            }

        if not lecture.is_active:
            return {
                "status": "lecture_inactive",
                "message": "Lecture is not active.",
                "attendance": None
            }

        # 4. Check lecture schedule
        time_result = self.check_lecture_time(lecture)

        if time_result["status"] != "valid":
            return {
                "status": time_result["status"],
                "message": time_result["message"],
                "attendance": None
            }

        # 5. Check enrollment
        enrollment = db.query(LectureEnrollment).filter(
            LectureEnrollment.student_id == student_id,
            LectureEnrollment.lecture_id == lecture_id
        ).first()

        if enrollment is None:
            return {
                "status": "not_enrolled",
                "message": "Student is not enrolled in this lecture.",
                "attendance": None
            }

        # 6. Prevent duplicate attendance
        existing_record = get_attendance_by_student_and_lecture(
            db,
            student_id,
            lecture_id
        )

        if existing_record is not None:
            return {
                "status": "already_recorded",
                "message": "Attendance was already recorded.",
                "attendance": existing_record
            }

        # 7. Record attendance
        attendance = record_attendance(
            db,
            student_id=student_id,
            lecture_id=lecture_id,
            status="present"
        )

        return {
            "status": "present",
            "message": "Attendance recorded successfully.",
            "attendance": attendance
        }

    # ==========================================
    # FINALIZE LECTURE
    # ==========================================

    def finalize_lecture(self, db, lecture_id):

        # 1. Check lecture
        lecture = get_lecture_by_id(db, lecture_id)

        if lecture is None:
            return {
                "status": "lecture_not_found",
                "message": "Lecture does not exist.",
                "absent_count": 0
            }

        if not lecture.is_active:
            return {
                "status": "lecture_already_closed",
                "message": "Lecture is already inactive.",
                "absent_count": 0
            }

        # 2. Check lecture end time
        now = datetime.now()

        end_datetime = datetime.combine(
            lecture.lecture_date,
            lecture.end_time
        )

        if now < end_datetime:
            return {
                "status": "lecture_not_finished",
                "message": "Cannot close lecture before its scheduled end time.",
                "absent_count": 0
            }

        # 3. Mark enrolled students without attendance as absent
        absent_count = finalize_lecture_attendance(
            db,
            lecture_id
        )

        # 4. Close lecture
        lecture.is_active = False

        db.commit()

        return {
            "status": "finalized",
            "message": "Lecture finalized successfully.",
            "absent_count": absent_count
        }

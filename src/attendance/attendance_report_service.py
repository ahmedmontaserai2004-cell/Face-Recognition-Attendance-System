
from src.database.models import (
    Student,
    Lecture,
    Attendance,
    LectureEnrollment
)


class AttendanceReportService:

    # ==========================================
    # LECTURE ATTENDANCE REPORT
    # ==========================================

    def get_lecture_report(self, db, lecture_id):

        lecture = db.query(Lecture).filter(
            Lecture.id == lecture_id
        ).first()

        if lecture is None:
            raise ValueError("Lecture not found")

        enrollments = db.query(LectureEnrollment).join(
            Student,
            LectureEnrollment.student_id == Student.id
        ).filter(
            LectureEnrollment.lecture_id == lecture_id
        ).all()

        report = []

        present_count = 0
        absent_count = 0
        pending_count = 0

        for enrollment in enrollments:

            student = enrollment.student

            attendance = db.query(Attendance).filter(
                Attendance.student_id == student.id,
                Attendance.lecture_id == lecture_id
            ).first()

            if attendance is None:
                status = "pending" if lecture.is_active else "missing_record"

            else:
                status = attendance.status

            if status == "present":
                present_count += 1

            elif status == "absent":
                absent_count += 1

            else:
                pending_count += 1

            report.append({
                "student_id": student.id,
                "student_code": student.student_code,
                "student_name": student.full_name,
                "status": status,
                "check_in_time": (
                    attendance.check_in_time
                    if attendance else None
                )
            })

        return {
            "lecture_id": lecture.id,
            "lecture_name": lecture.lecture_name,
            "course_name": lecture.course_name,
            "is_active": lecture.is_active,
            "total_enrolled": len(enrollments),
            "present": present_count,
            "absent": absent_count,
            "pending": pending_count,
            "students": report
        }

    # ==========================================
    # STUDENT ATTENDANCE HISTORY
    # ==========================================

    def get_student_report(self, db, student_id):

        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if student is None:
            raise ValueError("Student not found")

        enrollments = db.query(LectureEnrollment).filter(
            LectureEnrollment.student_id == student_id
        ).all()

        report = []

        for enrollment in enrollments:

            lecture = enrollment.lecture

            attendance = db.query(Attendance).filter(
                Attendance.student_id == student_id,
                Attendance.lecture_id == lecture.id
            ).first()

            if attendance is None:
                status = "pending" if lecture.is_active else "missing_record"

            else:
                status = attendance.status

            report.append({
                "lecture_id": lecture.id,
                "lecture_name": lecture.lecture_name,
                "course_name": lecture.course_name,
                "lecture_date": lecture.lecture_date,
                "status": status,
                "check_in_time": (
                    attendance.check_in_time
                    if attendance else None
                )
            })

        return {
            "student_id": student.id,
            "student_code": student.student_code,
            "student_name": student.full_name,
            "total_enrollments": len(enrollments),
            "lectures": report
        }

    # ==========================================
    # STUDENT ATTENDANCE SUMMARY
    # ==========================================

    def get_student_summary(self, db, student_id):

        student = db.query(Student).filter(
            Student.id == student_id
        ).first()

        if student is None:
            raise ValueError("Student not found")

        enrollments = db.query(LectureEnrollment).filter(
            LectureEnrollment.student_id == student_id
        ).all()

        present_count = 0
        absent_count = 0
        pending_count = 0

        for enrollment in enrollments:

            lecture = enrollment.lecture

            attendance = db.query(Attendance).filter(
                Attendance.student_id == student_id,
                Attendance.lecture_id == lecture.id
            ).first()

            if attendance is None:
                if lecture.is_active:
                    pending_count += 1
                else:
                    pending_count += 1

            elif attendance.status == "present":
                present_count += 1

            elif attendance.status == "absent":
                absent_count += 1

        recorded_count = present_count + absent_count

        if recorded_count > 0:
            attendance_percentage = (
                present_count / recorded_count
            ) * 100
        else:
            attendance_percentage = 0.0

        return {
            "student_id": student.id,
            "student_code": student.student_code,
            "student_name": student.full_name,
            "total_enrollments": len(enrollments),
            "present": present_count,
            "absent": absent_count,
            "pending": pending_count,
            "recorded_lectures": recorded_count,
            "attendance_percentage": round(
                attendance_percentage,
                2
            )
        }

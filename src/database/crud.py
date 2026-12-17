
from datetime import datetime, timedelta

from sqlalchemy.exc import IntegrityError

from src.database.models import (
    Student,
    FaceEmbedding,
    LectureSchedule,
    ScheduleEnrollment,
    Lecture,
    LectureEnrollment,
    Attendance
)

from src.face_recognition.embedding_manager import EmbeddingManager


embedding_manager = EmbeddingManager()


# ==========================================
# STUDENT OPERATIONS
# ==========================================

def create_student(
    db,
    student_code,
    full_name,
    email=None,
    department=None,
    level=None,
    commit=True
):
    student = Student(
        student_code=student_code,
        full_name=full_name,
        email=email,
        department=department,
        level=level
    )

    try:
        db.add(student)

        if commit:
            db.commit()
            db.refresh(student)
        else:
            db.flush()

        return student

    except IntegrityError:
        db.rollback()
        raise ValueError("Student code or email already exists")


def get_student_by_id(db, student_id):
    return db.query(Student).filter(
        Student.id == student_id
    ).first()


def get_student_by_code(db, student_code):
    return db.query(Student).filter(
        Student.student_code == student_code
    ).first()


def get_all_students(db, active_only=True):
    query = db.query(Student)

    if active_only:
        query = query.filter(Student.is_active == True)

    return query.all()


def update_student(db, student_id, **kwargs):

    student = get_student_by_id(db, student_id)

    if student is None:
        raise ValueError("Student not found")

    allowed_fields = {
        "student_code",
        "full_name",
        "email",
        "department",
        "level",
        "is_active"
    }

    for key, value in kwargs.items():

        if key not in allowed_fields:
            raise ValueError(f"Invalid student field: {key}")

        setattr(student, key, value)

    try:
        db.commit()
        db.refresh(student)
        return student

    except IntegrityError:
        db.rollback()
        raise ValueError("Student code or email already exists")


def delete_student(db, student_id):

    student = get_student_by_id(db, student_id)

    if student is None:
        raise ValueError("Student not found")

    try:
        # 1. Delete attendance records
        db.query(Attendance).filter(
            Attendance.student_id == student_id
        ).delete(synchronize_session=False)

        # 2. Delete lecture enrollments
        db.query(LectureEnrollment).filter(
            LectureEnrollment.student_id == student_id
        ).delete(synchronize_session=False)

        # 3. Delete schedule enrollments
        db.query(ScheduleEnrollment).filter(
            ScheduleEnrollment.student_id == student_id
        ).delete(synchronize_session=False)

        # 4. Delete face embeddings
        db.query(FaceEmbedding).filter(
            FaceEmbedding.student_id == student_id
        ).delete(synchronize_session=False)

        # 5. Delete student
        db.delete(student)

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise


# ==========================================
# FACE EMBEDDING OPERATIONS
# ==========================================

def create_face_embedding(
    db,
    student_id,
    embedding,
    commit=True
):

    student = get_student_by_id(db, student_id)

    if student is None:
        raise ValueError("Student not found")

    if not student.is_active:
        raise ValueError("Student is inactive")

    embedding_bytes = embedding_manager.serialize(embedding)

    face_embedding = FaceEmbedding(
        student_id=student_id,
        embedding=embedding_bytes
    )

    db.add(face_embedding)

    if commit:
        db.commit()
        db.refresh(face_embedding)
    else:
        db.flush()

    return face_embedding


def get_student_embeddings(db, student_id):

    records = db.query(FaceEmbedding).filter(
        FaceEmbedding.student_id == student_id
    ).all()

    return [
        embedding_manager.deserialize(record.embedding)
        for record in records
    ]


def get_all_face_embeddings(db, active_only=True):

    query = db.query(FaceEmbedding).join(Student)

    if active_only:
        query = query.filter(Student.is_active == True)

    records = query.all()

    return [
        {
            "student_id": record.student_id,
            "embedding_id": record.id,
            "embedding": embedding_manager.deserialize(
                record.embedding
            )
        }
        for record in records
    ]


def delete_face_embedding(db, embedding_id):

    record = db.query(FaceEmbedding).filter(
        FaceEmbedding.id == embedding_id
    ).first()

    if record is None:
        raise ValueError("Face embedding not found")

    db.delete(record)
    db.commit()

    return True


# ==========================================
# LECTURE SCHEDULE OPERATIONS
# ==========================================

def get_schedule_by_id(db, schedule_id):

    return db.query(LectureSchedule).filter(
        LectureSchedule.id == schedule_id
    ).first()


def get_all_schedules(db, active_only=False):

    query = db.query(LectureSchedule)

    if active_only:
        query = query.filter(
            LectureSchedule.is_active == True
        )

    return query.order_by(
        LectureSchedule.start_date
    ).all()


def generate_schedule_lectures(db, schedule):

    if schedule.weekday not in range(7):
        raise ValueError("Weekday must be between 0 and 6")

    if schedule.start_time >= schedule.end_time:
        raise ValueError("End time must be after start time")

    if schedule.start_date > schedule.end_date:
        raise ValueError("Invalid schedule date range")

    current_date = schedule.start_date

    # Find the first matching weekday
    days_until_weekday = (
        schedule.weekday - current_date.weekday()
    ) % 7

    current_date += timedelta(days=days_until_weekday)

    generated_lectures = []

    try:

        while current_date <= schedule.end_date:

            # Prevent duplicate lecture generation
            existing_lecture = db.query(Lecture).filter(
                Lecture.schedule_id == schedule.id,
                Lecture.lecture_date == current_date
            ).first()

            if existing_lecture is None:

                lecture = Lecture(
                    lecture_name=schedule.lecture_name,
                    course_name=schedule.course_name,
                    lecture_date=current_date,
                    start_time=schedule.start_time,
                    end_time=schedule.end_time,
                    schedule_id=schedule.id
                )

                db.add(lecture)
                db.flush()

                # Get students enrolled in this schedule
                schedule_enrollments = db.query(
                    ScheduleEnrollment
                ).filter(
                    ScheduleEnrollment.schedule_id == schedule.id
                ).all()

                lecture_start = datetime.combine(
                    current_date,
                    schedule.start_time
                )

                for schedule_enrollment in schedule_enrollments:

                    if schedule_enrollment.enrolled_at > lecture_start:
                        continue

                    db.add(
                        LectureEnrollment(
                            student_id=schedule_enrollment.student_id,
                            lecture_id=lecture.id
                        )
                    )

                generated_lectures.append(lecture)

            current_date += timedelta(days=7)

        db.flush()

        return generated_lectures

    except Exception:
        raise


def create_lecture_schedule(
    db,
    lecture_name,
    course_name,
    weekday,
    start_time,
    end_time,
    start_date,
    end_date
):

    if weekday not in range(7):
        raise ValueError("Weekday must be between 0 and 6")

    if start_time >= end_time:
        raise ValueError("End time must be after start time")

    if start_date > end_date:
        raise ValueError("Start date must be before end date")

    schedule = LectureSchedule(
        lecture_name=lecture_name,
        course_name=course_name,
        weekday=weekday,
        start_time=start_time,
        end_time=end_time,
        start_date=start_date,
        end_date=end_date
    )

    try:

        db.add(schedule)
        db.flush()

        # Generate all lectures for the semester
        generate_schedule_lectures(db, schedule)

        db.commit()
        db.refresh(schedule)

        return schedule

    except Exception:
        db.rollback()
        raise


def enroll_student_in_schedule(
    db,
    student_id,
    schedule_id
):

    student = get_student_by_id(db, student_id)

    if student is None:
        raise ValueError("Student not found")

    if not student.is_active:
        raise ValueError("Student is inactive")

    schedule = get_schedule_by_id(db, schedule_id)

    if schedule is None:
        raise ValueError("Schedule not found")

    if not schedule.is_active:
        raise ValueError("Schedule is inactive")

    existing = db.query(ScheduleEnrollment).filter(
        ScheduleEnrollment.student_id == student_id,
        ScheduleEnrollment.schedule_id == schedule_id
    ).first()

    if existing is not None:
        return existing

    enrollment_date = datetime.now()

    schedule_enrollment = ScheduleEnrollment(
        student_id=student_id,
        schedule_id=schedule_id,
        enrolled_at=enrollment_date
    )

    try:

        db.add(schedule_enrollment)
        db.flush()

        # Get lectures that have not started yet
        lectures = db.query(Lecture).filter(
            Lecture.schedule_id == schedule_id
        ).all()

        for lecture in lectures:

            lecture_start = datetime.combine(
                lecture.lecture_date,
                lecture.start_time
            )

            if lecture_start < enrollment_date:
                continue

            existing_lecture_enrollment = db.query(
                LectureEnrollment
            ).filter(
                LectureEnrollment.student_id == student_id,
                LectureEnrollment.lecture_id == lecture.id
            ).first()

            if existing_lecture_enrollment is None:

                db.add(
                    LectureEnrollment(
                        student_id=student_id,
                        lecture_id=lecture.id
                    )
                )

        db.commit()
        db.refresh(schedule_enrollment)

        return schedule_enrollment

    except IntegrityError:

        db.rollback()

        existing = db.query(ScheduleEnrollment).filter(
            ScheduleEnrollment.student_id == student_id,
            ScheduleEnrollment.schedule_id == schedule_id
        ).first()

        if existing is not None:
            return existing

        raise ValueError("Could not enroll student in schedule")

    except Exception:
        db.rollback()
        raise


def get_schedule_enrollments(db, schedule_id):

    return db.query(ScheduleEnrollment).filter(
        ScheduleEnrollment.schedule_id == schedule_id
    ).all()


def remove_schedule_enrollment(
    db,
    student_id,
    schedule_id
):

    enrollment = db.query(ScheduleEnrollment).filter(
        ScheduleEnrollment.student_id == student_id,
        ScheduleEnrollment.schedule_id == schedule_id
    ).first()

    if enrollment is None:
        raise ValueError("Schedule enrollment not found")

    # Check whether attendance exists in any lecture
    attendance_exists = db.query(Attendance).join(
        Lecture,
        Attendance.lecture_id == Lecture.id
    ).filter(
        Attendance.student_id == student_id,
        Lecture.schedule_id == schedule_id
    ).first()

    if attendance_exists is not None:
        raise ValueError(
            "Cannot remove schedule enrollment after attendance "
            "has been recorded"
        )

    try:

        # Get lecture enrollments belonging to this schedule
        lecture_enrollments = db.query(
            LectureEnrollment
        ).join(
            Lecture,
            LectureEnrollment.lecture_id == Lecture.id
        ).filter(
            LectureEnrollment.student_id == student_id,
            Lecture.schedule_id == schedule_id
        ).all()

        for lecture_enrollment in lecture_enrollments:
            db.delete(lecture_enrollment)

        db.delete(enrollment)

        db.commit()

        return True

    except Exception:
        db.rollback()
        raise


# ==========================================
# LECTURE OPERATIONS
# ==========================================

def create_lecture(
    db,
    lecture_name,
    course_name,
    lecture_date,
    start_time,
    end_time
):

    if start_time >= end_time:
        raise ValueError("End time must be after start time")

    lecture = Lecture(
        lecture_name=lecture_name,
        course_name=course_name,
        lecture_date=lecture_date,
        start_time=start_time,
        end_time=end_time
    )

    db.add(lecture)
    db.commit()
    db.refresh(lecture)

    return lecture


def get_lecture_by_id(db, lecture_id):

    return db.query(Lecture).filter(
        Lecture.id == lecture_id
    ).first()


def get_all_lectures(db, active_only=False):

    query = db.query(Lecture)

    if active_only:
        query = query.filter(Lecture.is_active == True)

    return query.all()


def update_lecture(db, lecture_id, **kwargs):

    lecture = get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise ValueError("Lecture not found")

    allowed_fields = {
        "lecture_name",
        "course_name",
        "lecture_date",
        "start_time",
        "end_time",
        "is_active"
    }

    for key, value in kwargs.items():

        if key not in allowed_fields:
            raise ValueError(f"Invalid lecture field: {key}")

        setattr(lecture, key, value)

    if lecture.start_time >= lecture.end_time:
        raise ValueError("End time must be after start time")

    db.commit()
    db.refresh(lecture)

    return lecture


def delete_lecture(db, lecture_id):

    lecture = get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise ValueError("Lecture not found")

    if lecture.attendance_records or lecture.enrollments:
        raise ValueError(
            "Cannot delete lecture with attendance or enrollments. "
            "Deactivate the lecture instead."
        )

    db.delete(lecture)
    db.commit()

    return True


# ==========================================
# LECTURE ENROLLMENT OPERATIONS
# ==========================================

def enroll_student(db, student_id, lecture_id):

    student = get_student_by_id(db, student_id)

    if student is None:
        raise ValueError("Student not found")

    if not student.is_active:
        raise ValueError("Student is inactive")

    lecture = get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise ValueError("Lecture not found")

    if not lecture.is_active:
        raise ValueError("Lecture is inactive")

    existing = db.query(LectureEnrollment).filter(
        LectureEnrollment.student_id == student_id,
        LectureEnrollment.lecture_id == lecture_id
    ).first()

    if existing is not None:
        return existing

    enrollment = LectureEnrollment(
        student_id=student_id,
        lecture_id=lecture_id
    )

    try:

        db.add(enrollment)
        db.commit()
        db.refresh(enrollment)

        return enrollment

    except IntegrityError:

        db.rollback()

        existing = db.query(LectureEnrollment).filter(
            LectureEnrollment.student_id == student_id,
            LectureEnrollment.lecture_id == lecture_id
        ).first()

        if existing is not None:
            return existing

        raise ValueError("Could not enroll student")


def get_lecture_enrollments(db, lecture_id):

    return db.query(LectureEnrollment).filter(
        LectureEnrollment.lecture_id == lecture_id
    ).all()


def get_student_enrollments(db, student_id):

    return db.query(LectureEnrollment).filter(
        LectureEnrollment.student_id == student_id
    ).all()


def remove_student_enrollment(
    db,
    student_id,
    lecture_id
):

    enrollment = db.query(LectureEnrollment).filter(
        LectureEnrollment.student_id == student_id,
        LectureEnrollment.lecture_id == lecture_id
    ).first()

    if enrollment is None:
        raise ValueError("Enrollment not found")

    attendance = db.query(Attendance).filter(
        Attendance.student_id == student_id,
        Attendance.lecture_id == lecture_id
    ).first()

    if attendance is not None:
        raise ValueError(
            "Cannot remove enrollment after attendance was recorded"
        )

    db.delete(enrollment)
    db.commit()

    return True


# ==========================================
# ATTENDANCE OPERATIONS
# ==========================================

def record_attendance(
    db,
    student_id,
    lecture_id,
    status="present"
):

    status = status.lower()

    if status not in {"present", "absent"}:
        raise ValueError("Invalid attendance status")

    student = get_student_by_id(db, student_id)

    if student is None:
        raise ValueError("Student not found")

    lecture = get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise ValueError("Lecture not found")

    existing = get_attendance_by_student_and_lecture(
        db,
        student_id,
        lecture_id
    )

    if existing is not None:
        return existing

    attendance = Attendance(
        student_id=student_id,
        lecture_id=lecture_id,
        status=status,
        check_in_time=(
            datetime.now() if status == "present" else None
        )
    )

    try:

        db.add(attendance)
        db.commit()
        db.refresh(attendance)

        return attendance

    except IntegrityError:

        db.rollback()

        existing = get_attendance_by_student_and_lecture(
            db,
            student_id,
            lecture_id
        )

        if existing is not None:
            return existing

        raise ValueError("Could not record attendance")


def get_student_attendance(db, student_id):

    return db.query(Attendance).filter(
        Attendance.student_id == student_id
    ).all()


def get_lecture_attendance(db, lecture_id):

    return db.query(Attendance).filter(
        Attendance.lecture_id == lecture_id
    ).all()


def get_attendance_by_student_and_lecture(
    db,
    student_id,
    lecture_id
):

    return db.query(Attendance).filter(
        Attendance.student_id == student_id,
        Attendance.lecture_id == lecture_id
    ).first()


def update_attendance(db, attendance_id, status):

    status = status.lower()

    if status not in {"present", "absent"}:
        raise ValueError("Invalid attendance status")

    attendance = db.query(Attendance).filter(
        Attendance.id == attendance_id
    ).first()

    if attendance is None:
        raise ValueError("Attendance record not found")

    attendance.status = status

    if status == "present" and attendance.check_in_time is None:
        attendance.check_in_time = datetime.now()

    if status == "absent":
        attendance.check_in_time = None

    db.commit()
    db.refresh(attendance)

    return attendance


def finalize_lecture_attendance(db, lecture_id):

    lecture = get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise ValueError("Lecture not found")

    enrollments = get_lecture_enrollments(db, lecture_id)

    added_absentees = 0

    try:

        for enrollment in enrollments:

            student = get_student_by_id(
                db,
                enrollment.student_id
            )

            if student is None or not student.is_active:
                continue

            existing = get_attendance_by_student_and_lecture(
                db,
                student.id,
                lecture_id
            )

            if existing is None:

                attendance = Attendance(
                    student_id=student.id,
                    lecture_id=lecture_id,
                    status="absent",
                    check_in_time=None
                )

                db.add(attendance)
                added_absentees += 1

        if added_absentees > 0:
            db.commit()

        return added_absentees

    except Exception:
        db.rollback()
        raise

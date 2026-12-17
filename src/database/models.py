
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    Date,
    Time,
    DateTime,
    LargeBinary,
    ForeignKey,
    UniqueConstraint,
    CheckConstraint,
    func
)

from sqlalchemy.orm import relationship

from src.database.database import Base


# ==========================================
# STUDENTS
# ==========================================

class Student(Base):

    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)

    student_code = Column(String(50), unique=True, nullable=False)
    full_name = Column(String(150), nullable=False)

    email = Column(String(150), unique=True, nullable=True)
    department = Column(String(100), nullable=True)
    level = Column(String(50), nullable=True)

    is_active = Column(Boolean, default=True, nullable=False)

    # Relationships
    face_embeddings = relationship(
        "FaceEmbedding",
        back_populates="student",
        cascade="all, delete-orphan"
    )

    attendance_records = relationship(
        "Attendance",
        back_populates="student"
    )

    # Enrollments in individual lectures
    enrollments = relationship(
        "LectureEnrollment",
        back_populates="student"
    )

    # Enrollments in weekly schedules
    schedule_enrollments = relationship(
        "ScheduleEnrollment",
        back_populates="student"
    )


# ==========================================
# FACE EMBEDDINGS
# ==========================================

class FaceEmbedding(Base):

    __tablename__ = "face_embeddings"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    embedding = Column(LargeBinary, nullable=False)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    # Relationship
    student = relationship(
        "Student",
        back_populates="face_embeddings"
    )


# ==========================================
# LECTURE SCHEDULES
# ==========================================

class LectureSchedule(Base):

    __tablename__ = "lecture_schedules"

    id = Column(Integer, primary_key=True, index=True)

    lecture_name = Column(String(150), nullable=False)
    course_name = Column(String(150), nullable=False)

    # Monday = 0 ... Sunday = 6
    weekday = Column(Integer, nullable=False)

    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    # Constraints
    __table_args__ = (

        CheckConstraint(
            "weekday >= 0 AND weekday <= 6",
            name="valid_schedule_weekday"
        ),

        CheckConstraint(
            "start_time < end_time",
            name="valid_schedule_time"
        ),

        CheckConstraint(
            "start_date <= end_date",
            name="valid_schedule_date_range"
        ),
    )

    # Relationships
    enrollments = relationship(
        "ScheduleEnrollment",
        back_populates="schedule"
    )

    lectures = relationship(
        "Lecture",
        back_populates="schedule"
    )


# ==========================================
# SCHEDULE ENROLLMENTS
# ==========================================

class ScheduleEnrollment(Base):

    __tablename__ = "schedule_enrollments"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    schedule_id = Column(
        Integer,
        ForeignKey("lecture_schedules.id"),
        nullable=False
    )

    # Date when the student enrolled in the course
    enrolled_at = Column(
        DateTime,
        server_default=func.now(),
        nullable=False
    )

    # Prevent duplicate course enrollment
    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "schedule_id",
            name="unique_student_schedule_enrollment"
        ),
    )

    # Relationships
    student = relationship(
        "Student",
        back_populates="schedule_enrollments"
    )

    schedule = relationship(
        "LectureSchedule",
        back_populates="enrollments"
    )


# ==========================================
# LECTURES
# ==========================================

class Lecture(Base):

    __tablename__ = "lectures"

    id = Column(Integer, primary_key=True, index=True)

    lecture_name = Column(String(150), nullable=False)
    course_name = Column(String(150), nullable=False)

    lecture_date = Column(Date, nullable=False)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)

    is_active = Column(Boolean, default=True, nullable=False)

    # Nullable to preserve manually created lectures
    schedule_id = Column(
        Integer,
        ForeignKey("lecture_schedules.id"),
        nullable=True
    )

    # Prevent generating the same lecture twice
    # Multiple manual lectures with schedule_id = NULL are allowed
    __table_args__ = (
        UniqueConstraint(
            "schedule_id",
            "lecture_date",
            name="unique_schedule_lecture_date"
        ),
    )

    # Relationships
    schedule = relationship(
        "LectureSchedule",
        back_populates="lectures"
    )

    attendance_records = relationship(
        "Attendance",
        back_populates="lecture"
    )

    enrollments = relationship(
        "LectureEnrollment",
        back_populates="lecture"
    )


# ==========================================
# LECTURE ENROLLMENTS
# ==========================================

class LectureEnrollment(Base):

    __tablename__ = "lecture_enrollments"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    lecture_id = Column(
        Integer,
        ForeignKey("lectures.id"),
        nullable=False
    )

    enrolled_at = Column(
        DateTime,
        server_default=func.now()
    )

    # Prevent duplicate enrollment
    __table_args__ = (
        UniqueConstraint(
            "student_id",
            "lecture_id",
            name="unique_student_lecture_enrollment"
        ),
    )

    # Relationships
    student = relationship(
        "Student",
        back_populates="enrollments"
    )

    lecture = relationship(
        "Lecture",
        back_populates="enrollments"
    )


# ==========================================
# ATTENDANCE
# ==========================================

class Attendance(Base):

    __tablename__ = "attendance"

    id = Column(Integer, primary_key=True, index=True)

    student_id = Column(
        Integer,
        ForeignKey("students.id"),
        nullable=False
    )

    lecture_id = Column(
        Integer,
        ForeignKey("lectures.id"),
        nullable=False
    )

    status = Column(String(20), nullable=False)

    check_in_time = Column(DateTime, nullable=True)

    created_at = Column(
        DateTime,
        server_default=func.now()
    )

    # Prevent duplicate attendance
    __table_args__ = (

        UniqueConstraint(
            "student_id",
            "lecture_id",
            name="unique_student_lecture"
        ),

        CheckConstraint(
            "status IN ('present', 'absent')",
            name="valid_attendance_status"
        ),
    )

    # Relationships
    student = relationship(
        "Student",
        back_populates="attendance_records"
    )

    lecture = relationship(
        "Lecture",
        back_populates="attendance_records"
    )

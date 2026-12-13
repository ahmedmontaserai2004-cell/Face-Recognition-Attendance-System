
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

    enrollments = relationship(
        "LectureEnrollment",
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

    # Relationships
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

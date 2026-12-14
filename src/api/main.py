
from datetime import date, time
from typing import Optional

import cv2
import numpy as np

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from pydantic import BaseModel, Field
from sqlalchemy import func, case

from src.database.database import SessionLocal
from src.database import crud
from src.application import AttendanceApplication

from src.database.models import (
    Student,
    Lecture,
    Attendance,
    LectureEnrollment
)


# =====================================================
# 1. APPLICATION INITIALIZATION
# =====================================================

app = FastAPI(
    title="Face Recognition Attendance System",
    description="Student, Lecture and Attendance Management API",
    version="2.0.0"
)

application = AttendanceApplication()


# =====================================================
# 2. DATABASE DEPENDENCY
# =====================================================

def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# =====================================================
# 3. PYDANTIC SCHEMAS
# =====================================================

class StudentCreate(BaseModel):
    student_code: str = Field(min_length=1)
    full_name: str = Field(min_length=1)
    email: Optional[str] = None
    department: Optional[str] = None
    level: Optional[str] = None


class StudentUpdate(BaseModel):
    full_name: Optional[str] = None
    email: Optional[str] = None
    department: Optional[str] = None
    level: Optional[str] = None


class LectureCreate(BaseModel):
    lecture_name: str = Field(min_length=1)
    course_name: str = Field(min_length=1)
    lecture_date: date
    start_time: time
    end_time: time


class LectureUpdate(BaseModel):
    lecture_name: Optional[str] = None
    course_name: Optional[str] = None
    lecture_date: Optional[date] = None
    start_time: Optional[time] = None
    end_time: Optional[time] = None


class EnrollmentCreate(BaseModel):
    student_id: int
    lecture_id: int


# =====================================================
# 4. SERIALIZERS
# =====================================================

def serialize_student(student):
    return {
        "id": student.id,
        "student_code": student.student_code,
        "full_name": student.full_name,
        "email": student.email,
        "department": student.department,
        "level": student.level,
        "is_active": student.is_active,
        "face_embeddings_count": len(student.face_embeddings)
    }


def serialize_lecture(lecture):
    return {
        "id": lecture.id,
        "lecture_name": lecture.lecture_name,
        "course_name": lecture.course_name,
        "lecture_date": lecture.lecture_date,
        "start_time": lecture.start_time,
        "end_time": lecture.end_time,
        "is_active": lecture.is_active
    }


def serialize_attendance(attendance):
    return {
        "id": attendance.id,
        "student_id": attendance.student_id,
        "lecture_id": attendance.lecture_id,
        "status": attendance.status,
        "check_in_time": attendance.check_in_time,
        "created_at": attendance.created_at
    }


# =====================================================
# 5. IMAGE HELPER
# =====================================================

async def decode_uploaded_image(file: UploadFile):

    if not file.content_type or not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail=f"{file.filename}: Uploaded file must be an image."
        )

    image_bytes = await file.read()

    if not image_bytes:
        raise HTTPException(
            status_code=400,
            detail=f"{file.filename}: Uploaded image is empty."
        )

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise HTTPException(
            status_code=400,
            detail=f"{file.filename}: Invalid image file."
        )

    return image


# =====================================================
# 6. REGISTRATION ERROR HANDLER
# =====================================================

def raise_registration_error(result):

    status = result.get("status")

    if status == "not_found":
        raise HTTPException(
            status_code=404,
            detail=result.get("message", "Student not found.")
        )

    if status == "inactive":
        raise HTTPException(
            status_code=400,
            detail=result.get("message", "Student is inactive.")
        )

    if status == "duplicate_face":
        raise HTTPException(
            status_code=409,
            detail={
                "message": result.get(
                    "message",
                    "This face is already registered."
                ),
                "existing_student_id": result.get("existing_student_id"),
                "existing_embedding_id": result.get("existing_embedding_id"),
                "similarity": result.get("similarity")
            }
        )

    if status in ["no_face", "multiple_faces", "error"]:
        raise HTTPException(
            status_code=400,
            detail=result.get(
                "message",
                "Face registration failed."
            )
        )


# =====================================================
# 7. ROOT AND HEALTH
# =====================================================

@app.get("/")
def root():
    return {
        "message": "Face Recognition Attendance API is running!",
        "status": "success"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "Face Recognition Attendance System"
    }


# =====================================================
# 8. STUDENT ENDPOINTS
# =====================================================

@app.post("/students", status_code=201, tags=["Students"])
def create_student(
    student_data: StudentCreate,
    db=Depends(get_db)
):
    try:
        result = application.student_service.add_student(
            db=db,
            **student_data.model_dump()
        )

        return {
            "status": result["status"],
            "message": result["message"],
            "student": serialize_student(result["student"])
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.get("/students", tags=["Students"])
def get_all_students(
    active_only: bool = True,
    db=Depends(get_db)
):
    students = crud.get_all_students(
        db,
        active_only=active_only
    )

    return {
        "status": "success",
        "total": len(students),
        "students": [
            serialize_student(student)
            for student in students
        ]
    }


@app.get("/students/{student_id}", tags=["Students"])
def get_student(
    student_id: int,
    db=Depends(get_db)
):
    student = crud.get_student_by_id(db, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    return {
        "status": "success",
        "student": serialize_student(student)
    }


@app.delete("/students/{student_id}", tags=["Students"])
def delete_student(
    student_id: int,
    db=Depends(get_db)
):
    try:
        crud.delete_student(db, student_id)

        return {
            "status": "deleted",
            "message": "Student and face embeddings deleted successfully.",
            "student_id": student_id
        }

    except ValueError as error:
        error_message = str(error)

        if error_message == "Student not found":
            raise HTTPException(
                status_code=404,
                detail=error_message
            )

        raise HTTPException(
            status_code=400,
            detail=error_message
        )


@app.put("/students/{student_id}", tags=["Students"])
def update_student(
    student_id: int,
    student_data: StudentUpdate,
    db=Depends(get_db)
):
    update_data = student_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update data provided."
        )

    try:
        result = application.student_service.update_student_info(
            db=db,
            student_id=student_id,
            **update_data
        )

        if result["status"] == "not_found":
            raise HTTPException(
                status_code=404,
                detail="Student not found."
            )

        return {
            "status": result["status"],
            "message": result["message"],
            "student": serialize_student(result["student"])
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.patch("/students/{student_id}/deactivate", tags=["Students"])
def deactivate_student(
    student_id: int,
    db=Depends(get_db)
):
    result = application.student_service.deactivate_student(
        db,
        student_id
    )

    if result["status"] == "not_found":
        raise HTTPException(
            status_code=404,
            detail=result["message"]
        )

    return {
        "status": result["status"],
        "message": result["message"]
    }


@app.patch("/students/{student_id}/activate", tags=["Students"])
def activate_student(
    student_id: int,
    db=Depends(get_db)
):
    result = application.student_service.activate_student(
        db,
        student_id
    )

    if result["status"] == "not_found":
        raise HTTPException(
            status_code=404,
            detail=result["message"]
        )

    return {
        "status": result["status"],
        "message": result["message"]
    }


# =====================================================
# 9. FACE REGISTRATION
# =====================================================

@app.post(
    "/students/register-with-faces",
    status_code=201,
    tags=["Face Registration"]
)
async def register_student_with_faces(
    student_code: str = Form(...),
    full_name: str = Form(...),
    email: Optional[str] = Form(None),
    department: Optional[str] = Form(None),
    level: Optional[str] = Form(None),
    files: list[UploadFile] = File(...),
    db=Depends(get_db)
):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="At least one face image is required."
        )

    images = []

    for uploaded_file in files:
        image = await decode_uploaded_image(uploaded_file)
        images.append(image)

    try:
        result = application.student_service.register_student_with_faces(
            db=db,
            student_code=student_code,
            full_name=full_name,
            email=email,
            department=department,
            level=level,
            images=images
        )

        if result["status"] != "created":
            raise_registration_error(result)

        return {
            "status": "created",
            "message": result["message"],
            "student": serialize_student(result["student"]),
            "registered_faces_count": result["registered_count"],
            "embedding_ids": result["embedding_ids"]
        }

    except HTTPException:
        raise

    except ValueError as error:
        db.rollback()

        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except Exception:
        db.rollback()
        raise


@app.post(
    "/students/{student_id}/faces",
    tags=["Face Registration"]
)
async def register_student_faces(
    student_id: int,
    files: list[UploadFile] = File(...),
    db=Depends(get_db)
):
    if not files:
        raise HTTPException(
            status_code=400,
            detail="At least one face image is required."
        )

    images = []

    for uploaded_file in files:
        image = await decode_uploaded_image(uploaded_file)
        images.append(image)

    result = application.student_service.register_faces(
        db=db,
        student_id=student_id,
        images=images
    )

    if result["status"] != "registered":
        raise_registration_error(result)

    return result


@app.post(
    "/students/{student_id}/face",
    tags=["Face Registration"]
)
async def register_student_face(
    student_id: int,
    file: UploadFile = File(...),
    db=Depends(get_db)
):
    image = await decode_uploaded_image(file)

    result = application.student_service.register_face(
        db=db,
        student_id=student_id,
        image=image
    )

    if result["status"] != "registered":
        raise_registration_error(result)

    return result


# =====================================================
# 10. LECTURE ENDPOINTS
# =====================================================

@app.post("/lectures", status_code=201, tags=["Lectures"])
def create_lecture(
    lecture_data: LectureCreate,
    db=Depends(get_db)
):
    if lecture_data.end_time <= lecture_data.start_time:
        raise HTTPException(
            status_code=400,
            detail="End time must be after start time."
        )

    try:
        lecture = crud.create_lecture(
            db=db,
            **lecture_data.model_dump()
        )

        return {
            "status": "created",
            "message": "Lecture created successfully.",
            "lecture": serialize_lecture(lecture)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


@app.get("/lectures", tags=["Lectures"])
def get_all_lectures(
    active_only: bool = False,
    db=Depends(get_db)
):
    lectures = crud.get_all_lectures(
        db,
        active_only=active_only
    )

    return {
        "status": "success",
        "total": len(lectures),
        "lectures": [
            serialize_lecture(lecture)
            for lecture in lectures
        ]
    }


@app.get("/lectures/{lecture_id}", tags=["Lectures"])
def get_lecture(
    lecture_id: int,
    db=Depends(get_db)
):
    lecture = crud.get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise HTTPException(
            status_code=404,
            detail="Lecture not found."
        )

    return {
        "status": "success",
        "lecture": serialize_lecture(lecture)
    }


@app.delete("/lectures/{lecture_id}", tags=["Lectures"])
def delete_lecture(
    lecture_id: int,
    db=Depends(get_db)
):
    try:
        crud.delete_lecture(db, lecture_id)

        return {
            "status": "deleted",
            "message": "Lecture deleted successfully.",
            "lecture_id": lecture_id
        }

    except ValueError as error:
        error_message = str(error)

        if error_message == "Lecture not found":
            raise HTTPException(
                status_code=404,
                detail=error_message
            )

        raise HTTPException(
            status_code=400,
            detail=error_message
        )


@app.put("/lectures/{lecture_id}", tags=["Lectures"])
def update_lecture(
    lecture_id: int,
    lecture_data: LectureUpdate,
    db=Depends(get_db)
):
    update_data = lecture_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update data provided."
        )

    lecture = crud.get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise HTTPException(
            status_code=404,
            detail="Lecture not found."
        )

    new_start = update_data.get("start_time", lecture.start_time)
    new_end = update_data.get("end_time", lecture.end_time)

    if new_start is not None and new_end is not None:
        if new_end <= new_start:
            raise HTTPException(
                status_code=400,
                detail="End time must be after start time."
            )

    try:
        updated_lecture = crud.update_lecture(
            db,
            lecture_id,
            **update_data
        )

        return {
            "status": "updated",
            "lecture": serialize_lecture(updated_lecture)
        }

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )


# =====================================================
# 11. ENROLLMENT ENDPOINTS
# =====================================================

@app.post("/enrollments", tags=["Enrollments"])
def enroll_student(
    enrollment_data: EnrollmentCreate,
    db=Depends(get_db)
):
    result = application.enrollment_service.enroll(
        db=db,
        student_id=enrollment_data.student_id,
        lecture_id=enrollment_data.lecture_id
    )

    if result["status"] in [
        "student_not_found",
        "lecture_not_found"
    ]:
        raise HTTPException(
            status_code=404,
            detail=result["message"]
        )

    if result["status"] in [
        "student_inactive",
        "lecture_inactive"
    ]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


@app.get(
    "/lectures/{lecture_id}/students",
    tags=["Enrollments"]
)
def get_lecture_students(
    lecture_id: int,
    db=Depends(get_db)
):
    result = application.enrollment_service.get_enrolled_students(
        db,
        lecture_id
    )

    if result["status"] == "lecture_not_found":
        raise HTTPException(
            status_code=404,
            detail="Lecture not found."
        )

    return result


@app.get(
    "/students/{student_id}/lectures",
    tags=["Enrollments"]
)
def get_student_lectures(
    student_id: int,
    db=Depends(get_db)
):
    result = application.enrollment_service.get_student_lectures(
        db,
        student_id
    )

    if result["status"] == "student_not_found":
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    return result


@app.delete(
    "/enrollments/{student_id}/{lecture_id}",
    tags=["Enrollments"]
)
def remove_enrollment(
    student_id: int,
    lecture_id: int,
    db=Depends(get_db)
):
    result = application.enrollment_service.remove_enrollment(
        db,
        student_id,
        lecture_id
    )

    if result["status"] in [
        "student_not_found",
        "lecture_not_found"
    ]:
        raise HTTPException(
            status_code=404,
            detail=result["message"]
        )

    if result["status"] == "not_removed":
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    return result


# =====================================================
# 12. ATTENDANCE ENDPOINTS
# =====================================================

@app.post(
    "/attendance/recognize/{lecture_id}",
    tags=["Attendance"]
)
async def recognize_and_mark_attendance(
    lecture_id: int,
    file: UploadFile = File(...),
    db=Depends(get_db)
):
    image = await decode_uploaded_image(file)

    recognition_result = application.recognition_service.recognize(
        db,
        image
    )

    attendance_result = application.attendance_service.mark_present(
        db=db,
        recognition_result=recognition_result,
        lecture_id=lecture_id
    )

    status = attendance_result.get("status")

    error_status_codes = {
        "lecture_not_started": 400,
        "lecture_ended": 400,
        "lecture_inactive": 400,
        "lecture_not_found": 404,
        "not_enrolled": 403,
        "already_recorded": 409,
        "student_not_active": 400,
        "invalid_student": 400,
        "recognition_failed": 400
    }

    if status in error_status_codes:
        raise HTTPException(
            status_code=error_status_codes[status],
            detail=attendance_result["message"]
        )

    if status != "present":
        raise HTTPException(
            status_code=400,
            detail=attendance_result.get(
                "message",
                "Attendance could not be recorded."
            )
        )

    return {
        "recognition": recognition_result,
        "attendance": attendance_result
    }


@app.get(
    "/lectures/{lecture_id}/attendance",
    tags=["Attendance"]
)
def get_lecture_attendance(
    lecture_id: int,
    db=Depends(get_db)
):
    lecture = crud.get_lecture_by_id(db, lecture_id)

    if lecture is None:
        raise HTTPException(
            status_code=404,
            detail="Lecture not found."
        )

    records = crud.get_lecture_attendance(
        db,
        lecture_id
    )

    return {
        "status": "success",
        "lecture_id": lecture_id,
        "total_records": len(records),
        "attendance": [
            serialize_attendance(record)
            for record in records
        ]
    }


@app.get(
    "/students/{student_id}/attendance",
    tags=["Attendance"]
)
def get_student_attendance(
    student_id: int,
    db=Depends(get_db)
):
    student = crud.get_student_by_id(db, student_id)

    if student is None:
        raise HTTPException(
            status_code=404,
            detail="Student not found."
        )

    records = crud.get_student_attendance(
        db,
        student_id
    )

    return {
        "status": "success",
        "student_id": student_id,
        "total_records": len(records),
        "attendance": [
            serialize_attendance(record)
            for record in records
        ]
    }


@app.post(
    "/lectures/{lecture_id}/finalize",
    tags=["Attendance"]
)
def finalize_lecture_attendance(
    lecture_id: int,
    db=Depends(get_db)
):
    result = application.attendance_service.finalize_lecture(
        db,
        lecture_id
    )

    status = result.get("status")

    if status == "lecture_not_found":
        raise HTTPException(
            status_code=404,
            detail=result["message"]
        )

    if status in [
        "lecture_already_closed",
        "lecture_not_finished"
    ]:
        raise HTTPException(
            status_code=400,
            detail=result["message"]
        )

    if status != "finalized":
        raise HTTPException(
            status_code=400,
            detail=result.get(
                "message",
                "Could not finalize lecture."
            )
        )

    return result


# =====================================================
# 13. REPORT ENDPOINTS
# =====================================================

@app.get(
    "/reports/lectures/{lecture_id}",
    tags=["Reports"]
)
def get_lecture_report(
    lecture_id: int,
    db=Depends(get_db)
):
    try:
        return application.report_service.get_lecture_report(
            db,
            lecture_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@app.get(
    "/reports/students/{student_id}",
    tags=["Reports"]
)
def get_student_report(
    student_id: int,
    db=Depends(get_db)
):
    try:
        return application.report_service.get_student_report(
            db,
            student_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


@app.get(
    "/reports/students/{student_id}/summary",
    tags=["Reports"]
)
def get_student_summary(
    student_id: int,
    db=Depends(get_db)
):
    try:
        return application.report_service.get_student_summary(
            db,
            student_id
        )

    except ValueError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        )


# =====================================================
# 14. DASHBOARD SUMMARY
# =====================================================

@app.get(
    "/dashboard/summary",
    tags=["Dashboard"]
)
def get_dashboard_summary(
    db=Depends(get_db)
):

    total_students = db.query(
        func.count(Student.id)
    ).scalar() or 0

    active_students = db.query(
        func.count(Student.id)
    ).filter(
        Student.is_active.is_(True)
    ).scalar() or 0

    total_lectures = db.query(
        func.count(Lecture.id)
    ).scalar() or 0

    active_lectures = db.query(
        func.count(Lecture.id)
    ).filter(
        Lecture.is_active.is_(True)
    ).scalar() or 0

    total_enrollments = db.query(
        func.count(LectureEnrollment.id)
    ).scalar() or 0

    attendance_stats = db.query(

        func.sum(
            case(
                (Attendance.status == "present", 1),
                else_=0
            )
        ).label("present"),

        func.sum(
            case(
                (Attendance.status == "absent", 1),
                else_=0
            )
        ).label("absent"),

        func.sum(
            case(
                (
                    Attendance.status.in_(["present", "absent"]),
                    0
                ),
                else_=1
            )
        ).label("pending")

    ).select_from(
        LectureEnrollment
    ).outerjoin(
        Attendance,
        (
            (Attendance.student_id == LectureEnrollment.student_id)
            &
            (Attendance.lecture_id == LectureEnrollment.lecture_id)
        )
    ).one()

    present = int(attendance_stats.present or 0)
    absent = int(attendance_stats.absent or 0)
    pending = int(attendance_stats.pending or 0)

    recorded_lectures = present + absent

    attendance_percentage = (
        (present / recorded_lectures) * 100
        if recorded_lectures > 0
        else 0.0
    )

    recent_lectures = db.query(
        Lecture
    ).order_by(
        Lecture.lecture_date.desc(),
        Lecture.id.desc()
    ).limit(5).all()

    return {
        "status": "success",
        "statistics": {
            "total_students": total_students,
            "active_students": active_students,
            "total_lectures": total_lectures,
            "active_lectures": active_lectures,
            "total_enrollments": total_enrollments,
            "present": present,
            "absent": absent,
            "pending": pending,
            "recorded_lectures": recorded_lectures,
            "attendance_percentage": round(
                attendance_percentage,
                2
            )
        },
        "recent_lectures": [
            serialize_lecture(lecture)
            for lecture in recent_lectures
        ]
    }


# =====================================================
# RUN SERVER
# =====================================================

# python -m uvicorn src.api.main:app --reload

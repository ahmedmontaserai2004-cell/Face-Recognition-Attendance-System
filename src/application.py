
from src.recognition.recognition_service import RecognitionService
from src.attendance.attendance_service import AttendanceService
from src.attendance.attendance_report_service import AttendanceReportService
from src.attendance.student_service import StudentService
from src.attendance.enrollment_service import EnrollmentService


class AttendanceApplication:

    def __init__(self):

        # Face Recognition
        self.recognition_service = RecognitionService()

        # Attendance
        self.attendance_service = AttendanceService()

        # Reports
        self.report_service = AttendanceReportService()

        # Student Management
        self.student_service = StudentService()

        # Enrollment
        self.enrollment_service = EnrollmentService()

        print("Attendance Application Initialized Successfully!")

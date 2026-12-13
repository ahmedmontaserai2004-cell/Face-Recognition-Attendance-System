import os

# Backend API configuration
API_BASE_URL = os.getenv(
    "API_BASE_URL",
    "http://127.0.0.1:8000"
)

# Frontend configuration
APP_TITLE = "Face Recognition Attendance System"
APP_ICON = "🎓"

# API request settings
API_TIMEOUT = 30


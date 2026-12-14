# 🎓 Face Recognition Attendance System

<p align="center">
  An AI-powered student attendance management system built with Python, Computer Vision, and Machine Learning.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.13-blue?logo=python" alt="Python">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi" alt="FastAPI">
  <img src="https://img.shields.io/badge/Streamlit-Frontend-FF4B4B?logo=streamlit" alt="Streamlit">
  <img src="https://img.shields.io/badge/InsightFace-Face%20Recognition-orange" alt="InsightFace">
  <img src="https://img.shields.io/badge/License-TBD-lightgrey" alt="License">
</p>

---

## 📌 Overview

The **Face Recognition Attendance System** is an intelligent attendance management application designed to automate student attendance using facial recognition technology.

The system identifies registered students by extracting facial embeddings from images using a pretrained InsightFace model. It then compares these embeddings with previously registered student data to recognize identities and record attendance.

The application provides a user-friendly dashboard for managing students, lectures, enrollments, attendance records, and reports.

It also includes a separate experimental page for evaluating a previously trained Linear SVM classifier.

## ✨ Key Features

### 👤 Student Management
- Register and manage student information.
- Register multiple face images for each student.
- Add additional face images to existing student profiles.
- Activate and deactivate student accounts.
- Detect duplicate faces during registration.

### 🧠 Face Recognition
- Pretrained InsightFace recognition pipeline.
- ArcFace-based facial embeddings.
- 512-dimensional face feature vectors.
- Face matching using cosine similarity.
- Unknown-person rejection using a configurable threshold.

### 📚 Lecture Management
- Create and manage lectures.
- Configure lecture dates and schedules.
- Manage student enrollment in lectures.
- Validate attendance against lecture schedules.

### 📸 Attendance Management
- Live face recognition for attendance.
- Automatic student identification.
- Attendance validation based on enrollment and lecture timing.
- Prevent duplicate attendance records.
- Finalize lectures and manage attendance records.

### 📊 Dashboard & Reports
- Attendance statistics.
- Student attendance summaries.
- Lecture-based reports.
- Centralized attendance management.

### 🧪 SVM Model Testing
A separate experimental page for testing a trained Linear SVM model.

The experimental pipeline uses:

1. Haar Cascade face detection.
2. Largest-face selection.
3. Grayscale conversion.
4. Image resizing to `200 × 200`.
5. Flattening into 40,000 features.
6. Pixel normalization by dividing by 255.
7. Linear SVM classification.

**Important:** This experimental SVM pipeline is independent of the main InsightFace attendance recognition system.

---

## 🏗️ System Architecture

The project follows a modular architecture:

| Component | Technology | Responsibility |
|---|---|---|
| Frontend | Streamlit | User interface and dashboard |
| Backend | FastAPI | API endpoints and business logic |
| Database | SQLite | Persistent application data |
| ORM | SQLAlchemy | Database operations |
| Face Recognition | InsightFace / ArcFace | Facial feature extraction |
| Image Processing | OpenCV | Image processing and face detection |
| Model Runtime | ONNX Runtime | Running pretrained recognition models |
| Machine Learning | Scikit-learn | Experimental SVM classifier |

### Face Recognition Workflow

```mermaid
flowchart TD
    A[Capture Student Image] --> B[Face Detection]
    B --> C[Pretrained InsightFace Model]
    C --> D[Extract 512D Embedding]
    D --> E[Store Embedding in Database]

    F[Live Camera Image] --> G[Detect Face]
    G --> H[Extract Face Embedding]
    H --> I[Compare with Registered Embeddings]
    I --> J{Similarity Threshold}
    J -->|Match| K[Identify Student]
    J -->|No Match| L[Unknown Person]
    K --> M[Validate Lecture and Enrollment]
    M --> N[Record Attendance]
```

---

## 📂 Project Structure

```text
FaceRecognitionAttendance/
│
├── config/
│
├── data/
│
├── database/
│
├── experiments/
│
├── frontend/
│   ├── components/
│   ├── config/
│   ├── services/
│   ├── views/
│   │   ├── dashboard.py
│   │   ├── students.py
│   │   ├── face_registration.py
│   │   ├── lectures.py
│   │   ├── enrollment.py
│   │   ├── database_management.py
│   │   ├── live_attendance.py
│   │   ├── reports.py
│   │   └── svm_model_testing.py
│   └── app.py
│
├── logs/
│
├── notebooks/
│
├── saved_models/
│
├── src/
│   ├── api/
│   ├── attendance/
│   ├── database/
│   └── face_recognition/
│
├── tests/
│
├── requirements.txt
├── .gitignore
└── README.md
```

---

## ⚙️ Installation & Setup

### 1. Clone the Repository

```bash
git clone https://github.com/ahmedmontaserai2004-cell/FaceRecognitionAttendance-V2.git
cd FaceRecognitionAttendance-V2
```

### 2. Create a Virtual Environment

```bash
python -m venv .venv
```

### 3. Activate the Environment

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Configure Environment Variables

Create a `.env` file in the project root if required by your local configuration.

Keep credentials, secrets, and private configuration values out of version control.

---

## 🚀 Running the Application

The system uses two separate processes: FastAPI for the backend and Streamlit for the frontend.

### Start the Backend

```bash
python -m uvicorn src.api.main:app --reload
```

The API will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

### Start the Frontend

Open another terminal and run:

```bash
python -m streamlit run frontend/app.py
```

The Streamlit application will usually be available at:

`http://localhost:8501`

---

## 🔬 Face Embeddings

The main recognition pipeline uses a pretrained InsightFace model rather than training a face recognition model from scratch.

For each detected face, the model extracts a 512-dimensional embedding representing facial features.

The system compares embeddings using cosine similarity:

\[
\text{Similarity}(A,B)=
\frac{A \cdot B}{\|A\|\|B\|}
\]

A configurable threshold determines whether a face matches a registered student or should be treated as unknown.

The recognition and duplicate-registration thresholds should be calibrated using representative genuine and impostor face comparisons.

---

## 🔐 Privacy & Data Protection

This project processes biometric information and student records.

- Obtain appropriate consent before collecting facial images.
- Keep student images and facial embeddings private.
- Never commit `.env`, credentials, or private database files.
- Exclude personal student data from public repositories.
- Apply suitable access controls when deploying the application.
- Follow applicable data protection requirements.

---

## 🛠️ Future Improvements

- Improve recognition robustness under different lighting and facial angles.
- Calibrate face matching thresholds using representative datasets.
- Add stronger unknown-person rejection.
- Improve database scalability and deployment architecture.
- Expand automated testing and monitoring.
- Add additional security and access-control mechanisms.

---

## 👨‍💻 Author

**Ahmed Montaser**

GitHub: [@ahmedmontaserai2004-cell](https://github.com/ahmedmontaserai2004-cell)

Project Repository: [FaceRecognitionAttendance-V2](https://github.com/ahmedmontaserai2004-cell/FaceRecognitionAttendance-V2)

---

<p align="center">
  <strong>Built with Python, Artificial Intelligence, Computer Vision, and Machine Learning.</strong>
</p>

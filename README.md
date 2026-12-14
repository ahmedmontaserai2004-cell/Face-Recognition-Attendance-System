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


from pathlib import Path

import cv2
import joblib
import numpy as np
import pandas as pd
import streamlit as st

from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    ConfusionMatrixDisplay
)

import matplotlib.pyplot as plt

from src.face_detection.face_detector import detect_faces


# ==========================================
# PATHS
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODEL_PATH = PROJECT_ROOT / "saved_models" / "linear_svm_model.joblib"


# ==========================================
# LOAD MODEL
# ==========================================

@st.cache_resource
def load_svm_model():

    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            f"Model not found: {MODEL_PATH}"
        )

    bundle = joblib.load(MODEL_PATH)

    model = bundle["model"]

    image_size = bundle["image_size"]

    return model, image_size, bundle


# ==========================================
# IMAGE PREPROCESSING
# ==========================================

def preprocess_image(image_bytes, image_size):

    image_array = np.frombuffer(
        image_bytes,
        dtype=np.uint8
    )

    image = cv2.imdecode(
        image_array,
        cv2.IMREAD_COLOR
    )

    if image is None:
        raise ValueError("Cannot read uploaded image.")

    gray = cv2.cvtColor(
        image,
        cv2.COLOR_BGR2GRAY
    )

    faces = cv2.CascadeClassifier(
        cv2.data.haarcascades
        + "haarcascade_frontalface_default.xml"
    ).detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(30, 30)
    )

    if len(faces) == 0:
        raise ValueError("No face detected in image.")

    x, y, w, h = max(
        faces,
        key=lambda face: face[2] * face[3]
    )

    face = image[y:y+h, x:x+w]

    gray_face = cv2.cvtColor(
        face,
        cv2.COLOR_BGR2GRAY
    )

    resized_face = cv2.resize(
        gray_face,
        tuple(image_size)
    )

    features = resized_face.flatten()

    features = features.astype(
        np.float32
    ) / 255.0

    return features, resized_face


# ==========================================
# SINGLE IMAGE PREDICTION
# ==========================================

def predict_student(model, features):

    features = features.reshape(1, -1)

    prediction = model.predict(features)[0]

    decision_scores = model.decision_function(features)

    if decision_scores.ndim == 1:
        score = float(np.abs(decision_scores[0]))
    else:
        score = float(np.max(decision_scores[0]))

    return prediction, score


# ==========================================
# SINGLE IMAGE TESTING
# ==========================================

def render_single_testing(model, image_size):

    st.subheader("Single Image Testing")

    uploaded_file = st.file_uploader(
        "Upload Student Image",
        type=["jpg", "jpeg", "png", "bmp", "webp"],
        key="svm_single_image"
    )

    if uploaded_file is None:
        return

    image_bytes = uploaded_file.getvalue()

    try:

        features, processed_face = preprocess_image(
            image_bytes,
            image_size
        )

        prediction, score = predict_student(
            model,
            features
        )

        col1, col2 = st.columns(2)

        with col1:
            st.image(
                image_bytes,
                caption="Original Image",
                use_container_width=True
            )

        with col2:
            st.image(
                processed_face,
                caption="Processed Face",
                clamp=True,
                use_container_width=True
            )

        st.success("Prediction Completed")

        st.metric(
            "Predicted Student",
            str(prediction)
        )

        st.metric(
            "Decision Score",
            f"{score:.4f}"
        )

        st.caption(
            "Decision Score is not a calibrated probability or "
            "a guaranteed confidence percentage."
        )

    except Exception as error:
        st.error(str(error))


# ==========================================
# BATCH DATASET TESTING
# ==========================================

def render_batch_testing(model, image_size):

    st.subheader("Batch Dataset Testing")

    st.info(
        "Upload a ZIP file containing folders named after each student. "
        "Each folder should contain that student's test images."
    )

    uploaded_zip = st.file_uploader(
        "Upload Test Dataset ZIP",
        type=["zip"],
        key="svm_test_dataset"
    )

    if uploaded_zip is None:
        return

    import tempfile
    import zipfile

    with tempfile.TemporaryDirectory() as temp_dir:

        zip_path = Path(temp_dir) / "dataset.zip"

        zip_path.write_bytes(
            uploaded_zip.getvalue()
        )

        try:

            with zipfile.ZipFile(zip_path, "r") as archive:

                for member in archive.infolist():

                    target = (
                        Path(temp_dir) / member.filename
                    ).resolve()

                    if not target.is_relative_to(
                        Path(temp_dir).resolve()
                    ):
                        raise ValueError(
                            "Invalid ZIP file structure."
                        )

                archive.extractall(temp_dir)

            image_extensions = {
                ".jpg", ".jpeg", ".png", ".bmp", ".webp"
            }

            y_true = []
            y_pred = []
            errors = []

            root = Path(temp_dir)

            for person_folder in sorted(root.iterdir()):

                if not person_folder.is_dir():
                    continue

                if person_folder.name.startswith("__"):
                    continue

                actual_label = person_folder.name

                for image_path in person_folder.rglob("*"):

                    if image_path.suffix.lower() not in image_extensions:
                        continue

                    try:

                        features, _ = preprocess_image(
                            image_path.read_bytes(),
                            image_size
                        )

                        prediction, _ = predict_student(
                            model,
                            features
                        )

                        y_true.append(actual_label)
                        y_pred.append(str(prediction))

                    except Exception as error:

                        errors.append({
                            "Image": image_path.name,
                            "Error": str(error)
                        })

            if not y_true:
                st.warning("No valid test images found.")
                return

            accuracy = accuracy_score(
                y_true,
                y_pred
            )

            report = classification_report(
                y_true,
                y_pred,
                output_dict=True,
                zero_division=0
            )

            report_df = pd.DataFrame(
                report
            ).transpose()

            col1, col2, col3 = st.columns(3)

            col1.metric(
                "Test Images",
                len(y_true)
            )

            col2.metric(
                "Accuracy",
                f"{accuracy * 100:.2f}%"
            )

            col3.metric(
                "Processing Errors",
                len(errors)
            )

            st.subheader("Classification Report")

            st.dataframe(
                report_df,
                use_container_width=True
            )

            labels = sorted(
                set(y_true) | set(y_pred)
            )

            cm = confusion_matrix(
                y_true,
                y_pred,
                labels=labels
            )

            fig, ax = plt.subplots(
                figsize=(12, 9)
            )

            display = ConfusionMatrixDisplay(
                confusion_matrix=cm,
                display_labels=labels
            )

            display.plot(
                ax=ax,
                cmap="Blues",
                xticks_rotation=90,
                values_format="d",
                colorbar=False
            )

            ax.set_title(
                "Linear SVM - Test Confusion Matrix"
            )

            plt.tight_layout()

            st.pyplot(fig)

            plt.close(fig)

            results_df = pd.DataFrame({
                "Actual": y_true,
                "Predicted": y_pred,
                "Correct": [
                    actual == predicted
                    for actual, predicted in zip(
                        y_true,
                        y_pred
                    )
                ]
            })

            st.subheader("Prediction Details")

            st.dataframe(
                results_df,
                use_container_width=True
            )

            if errors:

                st.subheader("Skipped Images")

                st.dataframe(
                    pd.DataFrame(errors),
                    use_container_width=True
                )

            csv = results_df.to_csv(
                index=False
            ).encode("utf-8-sig")

            st.download_button(
                "Download Test Results",
                csv,
                "svm_test_results.csv",
                "text/csv"
            )

        except Exception as error:

            st.error(
                f"Dataset processing failed: {error}"
            )


# ==========================================
# MAIN PAGE
# ==========================================

def render_svm_model_testing():

    from frontend.components.header import render_header

    render_header(
        title="SVM Model Testing",
        subtitle="Test and evaluate the trained Linear SVM face recognition model.",
        icon="🧠"
    )

    try:

        model, image_size, bundle = load_svm_model()

    except Exception as error:

        st.error(
            f"Could not load SVM model: {error}"
        )

        return

    st.success(
        "Linear SVM Model Loaded Successfully"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Model",
        bundle.get("model_name", "Linear SVM")
    )

    col2.metric(
        "Kernel",
        model.kernel
    )

    col3.metric(
        "Image Size",
        f"{image_size[0]} × {image_size[1]}"
    )

    st.divider()

    tab1, tab2 = st.tabs([
        "Single Image Testing",
        "Dataset Evaluation"
    ])

    with tab1:
        render_single_testing(
            model,
            image_size
        )

    with tab2:
        render_batch_testing(
            model,
            image_size
        )

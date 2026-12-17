
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, BadZipFile

import cv2
import joblib
import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt

from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    classification_report, confusion_matrix, ConfusionMatrixDisplay
)

from frontend.components.header import render_header


# ==========================================
# CONFIGURATION
# ==========================================

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "saved_models" / "best_linear_svm_pca_model.joblib"

IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
MAX_ZIP_SIZE = 100 * 1024 * 1024
MAX_EXTRACTED_SIZE = 500 * 1024 * 1024


# ==========================================
# STYLE
# ==========================================

def load_page_style():
    st.markdown("""
    <style>
    .svm-card {
        background:linear-gradient(135deg,#102B49,#0B1D36);
        border:1px solid #294765;border-radius:14px;
        padding:18px;margin-bottom:10px;
    }
    .svm-label {color:#9BB4CA;font-size:12px;margin-bottom:8px;}
    .svm-value {color:#55DDF2;font-size:23px;font-weight:750;overflow-wrap:anywhere;}
    </style>
    """, unsafe_allow_html=True)


def metric_card(label, value):
    st.markdown(f"""
    <div class="svm-card">
        <div class="svm-label">{label}</div>
        <div class="svm-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# LOAD MODEL
# ==========================================

@st.cache_resource
def load_resources():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

    bundle = joblib.load(MODEL_PATH)
    model = bundle["model"]
    pca = bundle.get("pca_extractor")

    if pca is None or model.kernel != "linear":
        raise ValueError("Invalid Linear SVM + PCA model bundle.")

    cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    )

    if cascade.empty():
        raise RuntimeError("Could not load Haar Cascade.")

    return model, pca, tuple(bundle["image_size"]), bundle, cascade


# ==========================================
# IMAGE PROCESSING & PREDICTION
# ==========================================

def preprocess_image(image_bytes, image_size, cascade):
    image = cv2.imdecode(
        np.frombuffer(image_bytes, np.uint8), cv2.IMREAD_COLOR
    )
    if image is None:
        raise ValueError("Invalid image.")

    gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    faces = cascade.detectMultiScale(
        gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
    )

    if len(faces) == 0:
        raise ValueError("No face detected.")

    x, y, w, h = max(faces, key=lambda f: f[2] * f[3])
    face = cv2.resize(gray[y:y+h, x:x+w], image_size)

    # Same preprocessing used during PCA + SVM training
    return face.flatten().astype(np.float32), face


def predict_student(model, pca, features):
    features_pca = pca.transform(features.reshape(1, -1))
    prediction = model.predict(features_pca)[0]
    scores = model.decision_function(features_pca)

    score = (
        float(abs(scores[0]))
        if scores.ndim == 1
        else float(np.max(np.abs(scores[0])))
    )
    return prediction, score


# ==========================================
# SINGLE IMAGE TEST
# ==========================================

def render_single_testing(model, pca, image_size, cascade):
    st.markdown("### Individual Recognition")
    st.caption("Test the trained Linear SVM + PCA model.")

    uploaded = st.file_uploader(
        "Choose Student Image",
        type=["jpg", "jpeg", "png", "bmp", "webp"],
        key="svm_single_image"
    )

    if not uploaded:
        st.info("Upload an image to start recognition.")
        return

    try:
        features, face = preprocess_image(
            uploaded.getvalue(), image_size, cascade
        )
        prediction, score = predict_student(model, pca, features)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("#### Original Image")
            st.image(uploaded.getvalue(), use_container_width=True)
        with col2:
            st.markdown("#### Processed Face")
            st.image(face, clamp=True, use_container_width=True)

        st.divider()
        col1, col2 = st.columns(2)
        with col1:
            metric_card("PREDICTED STUDENT", str(prediction))
        with col2:
            metric_card("DECISION SCORE", f"{score:.4f}")

        st.success("Prediction completed successfully.")
        st.caption("Decision Score is not a calibrated probability.")

    except Exception as error:
        st.error(f"Image processing failed: {error}")


# ==========================================
# ZIP EXTRACTION
# ==========================================

def extract_dataset(uploaded_zip, destination):
    if uploaded_zip.size > MAX_ZIP_SIZE:
        raise ValueError("ZIP file exceeds 100 MB.")

    with ZipFile(uploaded_zip) as archive:
        members = archive.infolist()

        if sum(m.file_size for m in members) > MAX_EXTRACTED_SIZE:
            raise ValueError("Extracted dataset exceeds 500 MB.")

        root = Path(destination).resolve()

        for member in members:
            target = (root / member.filename).resolve()

            if not target.is_relative_to(root):
                raise ValueError("Unsafe ZIP structure.")

            if ((member.external_attr >> 16) & 0o170000) == 0o120000:
                raise ValueError("Symbolic links are not allowed.")

        archive.extractall(destination)


# ==========================================
# DATASET EVALUATION
# ==========================================

def render_batch_testing(model, pca, image_size, cascade):
    st.markdown("### Dataset Performance Evaluation")
    st.caption("Evaluate the model using a ZIP dataset organized into student folders.")

    uploaded_zip = st.file_uploader(
        "Choose ZIP Dataset",
        type=["zip"],
        key="svm_test_dataset"
    )

    st.info("Each student must have a separate folder matching the model label.")

    if not uploaded_zip:
        return

    st.write(f"File: {uploaded_zip.name} | Size: {uploaded_zip.size / 1024**2:.2f} MB")

    if not st.button("Run Dataset Evaluation", type="primary",
                     use_container_width=True, key="run_svm_evaluation"):
        return

    try:
        with TemporaryDirectory() as temp_dir:
            with st.spinner("Extracting dataset..."):
                extract_dataset(uploaded_zip, temp_dir)

            root = Path(temp_dir)
            folders = [
                folder for folder in root.rglob("*")
                if folder.is_dir()
                and not any(
                    p.startswith(".") or p.startswith("__")
                    for p in folder.relative_to(root).parts
                )
                and any(
                    f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
                    for f in folder.iterdir()
                )
            ]

            images = [
                (folder, f)
                for folder in folders
                for f in folder.iterdir()
                if f.is_file() and f.suffix.lower() in IMAGE_EXTENSIONS
            ]

            if not images:
                st.warning("No valid student images found.")
                return

            actual, predicted, errors = [], [], []
            progress, status = st.progress(0), st.empty()

            for i, (folder, image_path) in enumerate(images):
                status.caption(f"Processing {i+1}/{len(images)}: {image_path.name}")

                try:
                    features, _ = preprocess_image(
                        image_path.read_bytes(), image_size, cascade
                    )
                    prediction, _ = predict_student(model, pca, features)
                    actual.append(folder.name)
                    predicted.append(str(prediction))

                except Exception as error:
                    errors.append({
                        "Image": image_path.name,
                        "Student": folder.name,
                        "Error": str(error)
                    })

                progress.progress((i + 1) / len(images))

            progress.empty()
            status.empty()

            if not actual:
                st.warning("No valid test images found.")
                return

            # Metrics
            metrics = [
                ("ACCURACY", accuracy_score(actual, predicted)),
                ("PRECISION", precision_score(actual, predicted, average="weighted", zero_division=0)),
                ("RECALL", recall_score(actual, predicted, average="weighted", zero_division=0)),
                ("F1 SCORE", f1_score(actual, predicted, average="weighted", zero_division=0))
            ]

            st.divider()
            st.markdown("### Evaluation Overview")
            columns = st.columns(4)

            for col, (label, value) in zip(columns, metrics):
                with col:
                    metric_card(label, f"{value * 100:.2f}%")

            labels = sorted(set(actual) | set(predicted))

            st.columns(3)[0].metric("Valid Images", len(actual))
            st.columns(3)[1].metric("Processing Errors", len(errors))
            st.columns(3)[2].metric("Student Classes", len(set(actual)))

            # Classification Report
            with st.expander("Classification Report", expanded=True):
                report = classification_report(
                    actual, predicted, labels=labels,
                    output_dict=True, zero_division=0
                )
                st.dataframe(
                    pd.DataFrame(report).transpose().round(4),
                    use_container_width=True
                )

            # Confusion Matrix
            with st.expander("Confusion Matrix", expanded=True):
                cm = confusion_matrix(actual, predicted, labels=labels)
                fig, ax = plt.subplots(figsize=(11, 7))

                ConfusionMatrixDisplay(
                    cm, display_labels=labels
                ).plot(
                    ax=ax, cmap="Blues", xticks_rotation=90,
                    values_format="d", colorbar=False
                )

                ax.set_title("Linear SVM + PCA - Confusion Matrix")
                plt.tight_layout()
                st.pyplot(fig)
                plt.close(fig)

            # Prediction Details
            results = pd.DataFrame({
                "Actual": actual,
                "Predicted": predicted,
                "Correct": np.array(actual) == np.array(predicted)
            })

            st.divider()
            st.markdown("### Prediction Details")

            c1, c2 = st.columns(2)
            c1.metric("Correct Predictions", int(results["Correct"].sum()))
            c2.metric("Incorrect Predictions", int((~results["Correct"]).sum()))

            st.dataframe(results, use_container_width=True, hide_index=True)

            st.download_button(
                "Download Evaluation Results",
                results.to_csv(index=False).encode("utf-8-sig"),
                "svm_test_results.csv",
                "text/csv",
                type="primary"
            )

            if errors:
                with st.expander(f"Skipped Images ({len(errors)})"):
                    st.dataframe(pd.DataFrame(errors), use_container_width=True)

            st.session_state["svm_last_results"] = {
                "actual": actual, "predicted": predicted, "errors": errors
            }

            st.success("Dataset evaluation completed.")

    except (BadZipFile, ValueError) as error:
        st.error(f"Dataset processing failed: {error}")
    except Exception as error:
        st.error(f"Unexpected error: {error}")


# ==========================================
# MAIN PAGE
# ==========================================

def render_svm_model_testing():
    load_page_style()

    render_header(
        title="SVM Model Testing",
        subtitle="Advanced evaluation of the Linear SVM + PCA face recognition model.",
        icon="cpu"
    )

    try:
        model, pca, image_size, bundle, cascade = load_resources()
    except Exception as error:
        st.error(f"Could not load model: {error}")
        return

    st.success("Linear SVM + PCA model loaded successfully.")

    col1, col2, col3 = st.columns(3)

    with col1:
        metric_card("MODEL", bundle.get("model_name", "Linear SVM + PCA"))
    with col2:
        metric_card("KERNEL", model.kernel.upper())
    with col3:
        metric_card("IMAGE SIZE", f"{image_size[0]} × {image_size[1]}")

    st.divider()

    single_tab, dataset_tab = st.tabs([
        "Single Image Testing", "Dataset Evaluation"
    ])

    with single_tab:
        render_single_testing(model, pca, image_size, cascade)

    with dataset_tab:
        render_batch_testing(model, pca, image_size, cascade)



# from pathlib import Path
# from tempfile import TemporaryDirectory
# from zipfile import ZipFile, BadZipFile

# import cv2
# import joblib
# import numpy as np
# import pandas as pd
# import streamlit as st
# import matplotlib.pyplot as plt

# from sklearn.metrics import (
#     accuracy_score,
#     classification_report,
#     confusion_matrix,
#     ConfusionMatrixDisplay,
#     precision_score,
#     recall_score,
#     f1_score,
# )

# from frontend.components.header import render_header


# # ==========================================
# # CONFIGURATION
# # ==========================================

# PROJECT_ROOT = Path(__file__).resolve().parents[2]
# MODEL_PATH = PROJECT_ROOT / "saved_models" / "linear_svm_model.joblib"

# IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}
# MAX_ZIP_SIZE = 100 * 1024 * 1024
# MAX_EXTRACTED_SIZE = 500 * 1024 * 1024


# # ==========================================
# # PAGE STYLE
# # ==========================================

# def load_page_style():
#     st.markdown("""
#     <style>
#     .svm-card {
#         background: linear-gradient(135deg,#102B49,#0B1D36);
#         border: 1px solid #294765;
#         border-radius: 14px;
#         padding: 18px;
#         margin-bottom: 10px;
#     }
#     .svm-label {
#         color: #9BB4CA;
#         font-size: 12px;
#         margin-bottom: 8px;
#     }
#     .svm-value {
#         color: #55DDF2;
#         font-size: 23px;
#         font-weight: 750;
#     }
#     .svm-section {
#         color: #55DDF2;
#         font-size: 13px;
#         font-weight: 700;
#         letter-spacing: 1px;
#         margin: 15px 0 8px;
#     }
#     </style>
#     """, unsafe_allow_html=True)


# def metric_card(label, value):
#     st.markdown(f"""
#     <div class="svm-card">
#         <div class="svm-label">{label}</div>
#         <div class="svm-value">{value}</div>
#     </div>
#     """, unsafe_allow_html=True)


# # ==========================================
# # MODEL & FACE DETECTOR
# # ==========================================

# @st.cache_resource
# def load_resources():
#     if not MODEL_PATH.exists():
#         raise FileNotFoundError(f"Model not found: {MODEL_PATH}")

#     bundle = joblib.load(MODEL_PATH)

#     cascade = cv2.CascadeClassifier(
#         cv2.data.haarcascades +
#         "haarcascade_frontalface_default.xml"
#     )

#     if cascade.empty():
#         raise RuntimeError("Could not load Haar Cascade.")

#     return (
#         bundle["model"],
#         tuple(bundle["image_size"]),
#         bundle,
#         cascade
#     )


# # ==========================================
# # IMAGE PROCESSING
# # ==========================================

# def preprocess_image(image_bytes, image_size, cascade):
#     image = cv2.imdecode(
#         np.frombuffer(image_bytes, dtype=np.uint8),
#         cv2.IMREAD_COLOR
#     )

#     if image is None:
#         raise ValueError("Invalid or unreadable image.")

#     gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

#     faces = cascade.detectMultiScale(
#         gray,
#         scaleFactor=1.1,
#         minNeighbors=5,
#         minSize=(30, 30)
#     )

#     if len(faces) == 0:
#         raise ValueError("No face detected.")

#     x, y, w, h = max(
#         faces,
#         key=lambda face: face[2] * face[3]
#     )

#     face = cv2.cvtColor(
#         image[y:y+h, x:x+w],
#         cv2.COLOR_BGR2GRAY
#     )

#     face = cv2.resize(face, image_size)

#     features = face.flatten().astype(np.float32) / 255.0

#     return features, face


# def predict_student(model, features):
#     features = features.reshape(1, -1)

#     prediction = model.predict(features)[0]
#     scores = model.decision_function(features)

#     score = (
#         float(abs(scores[0]))
#         if scores.ndim == 1
#         else float(np.max(np.abs(scores[0])))
#     )

#     return prediction, score


# # ==========================================
# # SINGLE IMAGE TEST
# # ==========================================

# def render_single_testing(model, image_size, cascade):
#     st.markdown("### Individual Recognition")
#     st.caption(
#         "Upload one student image to test the trained Linear SVM model."
#     )

#     uploaded_file = st.file_uploader(
#         "Choose Student Image",
#         type=["jpg", "jpeg", "png", "bmp", "webp"],
#         key="svm_single_image"
#     )

#     if not uploaded_file:
#         with st.container(border=True):
#             st.info(
#                 "Upload an image to start the recognition test."
#             )
#         return

#     image_bytes = uploaded_file.getvalue()

#     try:
#         features, processed_face = preprocess_image(
#             image_bytes,
#             image_size,
#             cascade
#         )

#         prediction, score = predict_student(model, features)

#         st.divider()

#         original_col, processed_col = st.columns(2)

#         with original_col:
#             st.markdown("#### Original Image")
#             st.image(
#                 image_bytes,
#                 use_container_width=True
#             )

#         with processed_col:
#             st.markdown("#### Processed Face")
#             st.image(
#                 processed_face,
#                 clamp=True,
#                 use_container_width=True
#             )

#         st.divider()

#         st.markdown("### Recognition Result")

#         result_col1, result_col2 = st.columns(2)

#         with result_col1:
#             metric_card("PREDICTED STUDENT", str(prediction))

#         with result_col2:
#             metric_card("DECISION SCORE", f"{score:.4f}")

#         st.success("Prediction completed successfully.")

#         st.caption(
#             "Decision Score is not a calibrated probability "
#             "or a confidence percentage."
#         )

#     except Exception as error:
#         st.error(f"Image processing failed: {error}")


# # ==========================================
# # ZIP VALIDATION
# # ==========================================

# def extract_dataset(uploaded_zip, destination):
#     if uploaded_zip.size > MAX_ZIP_SIZE:
#         raise ValueError("ZIP file exceeds the 100 MB upload limit.")

#     with ZipFile(uploaded_zip) as archive:
#         members = archive.infolist()

#         total_size = sum(member.file_size for member in members)

#         if total_size > MAX_EXTRACTED_SIZE:
#             raise ValueError(
#                 "Extracted dataset exceeds the 500 MB limit."
#             )

#         root = Path(destination).resolve()

#         for member in members:
#             target = (root / member.filename).resolve()

#             if not target.is_relative_to(root):
#                 raise ValueError("Unsafe ZIP file structure.")

#             file_type = (member.external_attr >> 16) & 0o170000

#             if file_type == 0o120000:
#                 raise ValueError("Symbolic links are not allowed.")

#         archive.extractall(destination)


# # ==========================================
# # DATASET EVALUATION
# # ==========================================

# def render_batch_testing(model, image_size, cascade):
#     st.markdown("### Dataset Performance Evaluation")
#     st.caption(
#         "Evaluate recognition performance using a ZIP dataset "
#         "organized into student folders."
#     )

#     with st.container(border=True):
#         st.markdown("#### Upload Test Dataset")

#         st.info(
#             "ZIP structure: each student must have a separate folder. "
#             "The folder name must match the model label."
#         )

#         uploaded_zip = st.file_uploader(
#             "Choose ZIP Dataset",
#             type=["zip"],
#             key="svm_test_dataset"
#         )

#         if uploaded_zip:
#             st.write(f"**File:** {uploaded_zip.name}")
#             st.write(
#                 f"**Size:** {uploaded_zip.size / (1024 * 1024):.2f} MB"
#             )

#     if not uploaded_zip:
#         return

#     if not st.button(
#         "Run Dataset Evaluation",
#         type="primary",
#         use_container_width=True,
#         key="run_svm_evaluation"
#     ):
#         return

#     try:
#         with TemporaryDirectory() as temp_dir:
#             with st.spinner("Extracting and processing dataset..."):
#                 extract_dataset(uploaded_zip, temp_dir)

#             root = Path(temp_dir)

#             folders = sorted(
#                 folder for folder in root.rglob("*")
#                 if folder.is_dir()
#                 and not any(
#                     part.startswith("__") or part.startswith(".")
#                     for part in folder.relative_to(root).parts
#                 )
#                 and any(
#                     file.suffix.lower() in IMAGE_EXTENSIONS
#                     for file in folder.rglob("*")
#                     if file.is_file()
#                 )
#             )

#             y_true, y_pred, errors = [], [], []

#             image_files = [
#                 (folder, image_path)
#                 for folder in folders
#                 for image_path in folder.rglob("*")
#                 if image_path.is_file()
#                 and image_path.suffix.lower() in IMAGE_EXTENSIONS
#             ]

#             progress = st.progress(0)
#             status = st.empty()

#             for index, (folder, image_path) in enumerate(image_files):
#                 status.caption(
#                     f"Processing {index + 1} of {len(image_files)}: "
#                     f"{image_path.name}"
#                 )

#                 try:
#                     features, _ = preprocess_image(
#                         image_path.read_bytes(),
#                         image_size,
#                         cascade
#                     )

#                     prediction, _ = predict_student(model, features)

#                     y_true.append(folder.name)
#                     y_pred.append(str(prediction))

#                 except Exception as error:
#                     errors.append({
#                         "Image": image_path.name,
#                         "Error": str(error)
#                     })

#                 progress.progress(
#                     (index + 1) / max(len(image_files), 1)
#                 )

#             progress.empty()
#             status.empty()

#             if not y_true:
#                 st.warning("No valid test images found.")
#                 return

#             # ------------------------------
#             # METRICS
#             # ------------------------------

#             accuracy = accuracy_score(y_true, y_pred)

#             precision = precision_score(
#                 y_true, y_pred,
#                 average="weighted",
#                 zero_division=0
#             )

#             recall = recall_score(
#                 y_true, y_pred,
#                 average="weighted",
#                 zero_division=0
#             )

#             f1 = f1_score(
#                 y_true, y_pred,
#                 average="weighted",
#                 zero_division=0
#             )

#             labels = sorted(set(y_true) | set(y_pred))

#             st.session_state["svm_last_results"] = {
#                 "actual": y_true,
#                 "predicted": y_pred,
#                 "errors": errors
#             }

#             st.divider()
#             st.markdown("### Evaluation Overview")

#             columns = st.columns(4)

#             values = [
#                 ("ACCURACY", f"{accuracy * 100:.2f}%"),
#                 ("PRECISION", f"{precision * 100:.2f}%"),
#                 ("RECALL", f"{recall * 100:.2f}%"),
#                 ("F1 SCORE", f"{f1 * 100:.2f}%")
#             ]

#             for column, (label, value) in zip(columns, values):
#                 with column:
#                     metric_card(label, value)

#             info1, info2, info3 = st.columns(3)

#             info1.metric("Valid Images", len(y_true))
#             info2.metric("Processing Errors", len(errors))
#             info3.metric("Student Classes", len(labels))

#             # ------------------------------
#             # CLASSIFICATION REPORT
#             # ------------------------------

#             st.divider()

#             with st.expander(
#                 "Classification Report",
#                 expanded=True
#             ):
#                 report = classification_report(
#                     y_true,
#                     y_pred,
#                     labels=labels,
#                     output_dict=True,
#                     zero_division=0
#                 )

#                 report_df = pd.DataFrame(report).transpose()

#                 st.dataframe(
#                     report_df.round(4),
#                     use_container_width=True
#                 )

#             # ------------------------------
#             # CONFUSION MATRIX
#             # ------------------------------

#             with st.expander(
#                 "Confusion Matrix",
#                 expanded=True
#             ):
#                 cm = confusion_matrix(
#                     y_true,
#                     y_pred,
#                     labels=labels
#                 )

#                 fig, ax = plt.subplots(figsize=(11, 7))

#                 ConfusionMatrixDisplay(
#                     confusion_matrix=cm,
#                     display_labels=labels
#                 ).plot(
#                     ax=ax,
#                     cmap="Blues",
#                     xticks_rotation=90,
#                     values_format="d",
#                     colorbar=False
#                 )

#                 ax.set_title("Linear SVM - Confusion Matrix")
#                 ax.set_xlabel("Predicted Label")
#                 ax.set_ylabel("Actual Label")

#                 plt.tight_layout()
#                 st.pyplot(fig)
#                 plt.close(fig)

#             # ------------------------------
#             # PREDICTION DETAILS
#             # ------------------------------

#             st.divider()
#             st.markdown("### Prediction Details")

#             results = pd.DataFrame({
#                 "Actual": y_true,
#                 "Predicted": y_pred,
#                 "Correct": [
#                     actual == predicted
#                     for actual, predicted in zip(y_true, y_pred)
#                 ]
#             })

#             correct_count = int(results["Correct"].sum())
#             incorrect_count = len(results) - correct_count

#             result_col1, result_col2 = st.columns(2)

#             result_col1.metric("Correct Predictions", correct_count)
#             result_col2.metric("Incorrect Predictions", incorrect_count)

#             st.dataframe(
#                 results,
#                 use_container_width=True,
#                 hide_index=True
#             )

#             st.download_button(
#                 "Download Evaluation Results",
#                 results.to_csv(index=False).encode("utf-8-sig"),
#                 "svm_test_results.csv",
#                 "text/csv",
#                 type="primary"
#             )

#             if errors:
#                 with st.expander(
#                     f"Skipped Images ({len(errors)})"
#                 ):
#                     st.dataframe(
#                         pd.DataFrame(errors),
#                         use_container_width=True,
#                         hide_index=True
#                     )

#             st.success("Dataset evaluation completed.")

#     except (BadZipFile, ValueError) as error:
#         st.error(f"Dataset processing failed: {error}")

#     except Exception as error:
#         st.error(f"Unexpected error: {error}")


# # ==========================================
# # MAIN PAGE
# # ==========================================

# def render_svm_model_testing():
#     load_page_style()

#     render_header(
#         title="SVM Model Testing",
#         subtitle=(
#             "Advanced evaluation and performance analysis "
#             "of the Linear SVM face recognition model."
#         ),
#         icon="cpu"
#     )

#     try:
#         model, image_size, bundle, cascade = load_resources()

#     except Exception as error:
#         st.error(f"Could not load model: {error}")
#         return

#     st.success("Linear SVM model loaded successfully.")

#     st.markdown("### Model Information")

#     col1, col2, col3 = st.columns(3)

#     with col1:
#         metric_card(
#             "MODEL",
#             bundle.get("model_name", "Linear SVM")
#         )

#     with col2:
#         metric_card("KERNEL", model.kernel)

#     with col3:
#         metric_card(
#             "IMAGE SIZE",
#             f"{image_size[0]} × {image_size[1]}"
#         )

#     st.divider()

#     single_tab, dataset_tab = st.tabs([
#         "Single Image Testing",
#         "Dataset Evaluation"
#     ])

#     with single_tab:
#         render_single_testing(
#             model,
#             image_size,
#             cascade
#         )

#     with dataset_tab:
#         render_batch_testing(
#             model,
#             image_size,
#             cascade
#         )

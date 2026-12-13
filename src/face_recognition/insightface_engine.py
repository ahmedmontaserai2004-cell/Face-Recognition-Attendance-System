
# import cv2
# import numpy as np
# from insightface.app import FaceAnalysis


# class InsightFaceEngine:

#     def __init__(
#         self,
#         model_name="buffalo_l",
#         providers=None,
#         det_size=(640, 640)
#     ):
#         if providers is None:
#             providers = ["CPUExecutionProvider"]

#         self.app = FaceAnalysis(
#             name=model_name,
#             providers=providers
#         )

#         self.app.prepare(
#             ctx_id=0,
#             det_size=det_size
#         )

#     def get_faces(self, image):
#         if image is None:
#             raise ValueError("Input image is empty")

#         faces = self.app.get(image)
#         return faces

#     def get_embeddings(self, image):
#         faces = self.get_faces(image)

#         embeddings = []

#         for face in faces:
#             embedding = face.normed_embedding

#             if embedding is None:
#                 embedding = face.embedding
#                 embedding = embedding / np.linalg.norm(embedding)

#             embeddings.append(embedding.astype(np.float32))

#         return embeddings

import cv2
import numpy as np

from insightface.app import FaceAnalysis


class InsightFaceEngine:

    def __init__(
        self,
        model_name="buffalo_l",
        providers=None,
        det_size=(640, 640)
    ):

        if providers is None:
            providers = ["CPUExecutionProvider"]

        self.app = FaceAnalysis(
            name=model_name,
            providers=providers
        )

        self.app.prepare(
            ctx_id=0,
            det_size=det_size
        )

    # ==========================================
    # FACE DETECTION
    # ==========================================

    def get_faces(self, image):

        if image is None:
            raise ValueError("Input image is empty")

        faces = self.app.get(image)

        return faces

    # ==========================================
    # IMAGE QUALITY ANALYSIS
    # ==========================================

    def analyze_image_quality(self, image, face):

        if image is None:
            raise ValueError("Input image is empty")

        height, width = image.shape[:2]

        # Face bounding box
        x1, y1, x2, y2 = face.bbox.astype(int)

        face_width = max(0, x2 - x1)
        face_height = max(0, y2 - y1)

        face_area_ratio = (
            (face_width * face_height) /
            (width * height)
        )

        # Crop detected face
        x1 = max(0, x1)
        y1 = max(0, y1)
        x2 = min(width, x2)
        y2 = min(height, y2)

        face_crop = image[y1:y2, x1:x2]

        if face_crop.size == 0:
            raise ValueError("Invalid face region")

        # Blur detection
        gray_face = cv2.cvtColor(
            face_crop,
            cv2.COLOR_BGR2GRAY
        )

        blur_score = cv2.Laplacian(
            gray_face,
            cv2.CV_64F
        ).var()

        # Brightness detection
        brightness = float(np.mean(gray_face))

        return {
            "face_width": face_width,
            "face_height": face_height,
            "face_area_ratio": float(face_area_ratio),
            "blur_score": float(blur_score),
            "brightness": brightness
        }

    # ==========================================
    # EMBEDDING EXTRACTION
    # ==========================================

    def get_embeddings(self, image):

        faces = self.get_faces(image)

        embeddings = []

        for face in faces:

            embedding = face.normed_embedding

            if embedding is None:

                embedding = face.embedding

                norm = np.linalg.norm(embedding)

                if norm == 0:
                    continue

                embedding = embedding / norm

            embeddings.append(
                embedding.astype(np.float32)
            )

        return embeddings


from pathlib import Path
import cv2
import numpy as np


class FeatureExtractor:

    def __init__(self, dataset_dir):
        self.dataset_dir = Path(dataset_dir)

    def extract_flatten(self, image_path):

        image = cv2.imread(
            str(image_path),
            cv2.IMREAD_GRAYSCALE
        )

        if image is None:
            raise ValueError(f"Cannot read image: {image_path}")

        return image.flatten()

    def extract_dataset(self):

        X = []
        y = []

        for person_folder in sorted(self.dataset_dir.iterdir()):

            if not person_folder.is_dir():
                continue

            label = person_folder.name

            images = sorted(person_folder.glob("*.png"))

            for image_path in images:

                features = self.extract_flatten(image_path)

                X.append(features)
                y.append(label)

        X = np.array(X)
        y = np.array(y)

        print("Feature Extraction Completed")
        print("X shape:", X.shape)
        print("y shape:", y.shape)
        print("Unique persons:", len(np.unique(y)))

        return X, y


from pathlib import Path
import cv2

from src.face_detection.face_detector import detect_faces


class FacePreprocessor:

    IMAGE_EXTENSIONS = {
        ".jpg", ".jpeg", ".png", ".bmp", ".webp"
    }

    def __init__(
        self,
        input_dir,
        output_dir,
        image_size=(200, 200)
    ):
        self.input_dir = Path(input_dir)
        self.output_dir = Path(output_dir)
        self.image_size = image_size

    def process_image(self, image_path):

        # 1. Face Detection
        image, faces = detect_faces(image_path)

        if len(faces) == 0:
            return None

        # Select the largest detected face
        x, y, w, h = max(
            faces,
            key=lambda face: face[2] * face[3]
        )

        # 2. Face Cropping
        face = image[y:y+h, x:x+w]

        # 3. Grayscale
        gray_face = cv2.cvtColor(
            face,
            cv2.COLOR_BGR2GRAY
        )

        # 4. Resize
        resized_face = cv2.resize(
            gray_face,
            self.image_size
        )

        return resized_face

    def process_dataset(self):

        total_images = 0
        processed_images = 0
        skipped_images = 0

        for person_folder in sorted(self.input_dir.iterdir()):

            if not person_folder.is_dir():
                continue

            person_output = self.output_dir / person_folder.name
            person_output.mkdir(
                parents=True,
                exist_ok=True
            )

            images = [
                path for path in person_folder.rglob("*")
                if path.is_file()
                and path.suffix.lower() in self.IMAGE_EXTENSIONS
            ]

            print(f"\nProcessing: {person_folder.name}")

            for image_path in images:

                total_images += 1

                try:
                    processed_face = self.process_image(image_path)

                    if processed_face is None:
                        skipped_images += 1
                        print(f"Face not detected: {image_path.name}")
                        continue

                    output_path = (
                        person_output /
                        f"{image_path.stem}.png"
                    )

                    cv2.imwrite(
                        str(output_path),
                        processed_face
                    )

                    processed_images += 1

                except Exception as error:
                    skipped_images += 1
                    print(f"Error in {image_path.name}: {error}")

        print("\n" + "=" * 40)
        print("PREPROCESSING COMPLETED")
        print("=" * 40)

        print("Total Images:", total_images)
        print("Processed Images:", processed_images)
        print("Skipped Images:", skipped_images)

        return {
            "total": total_images,
            "processed": processed_images,
            "skipped": skipped_images
        }

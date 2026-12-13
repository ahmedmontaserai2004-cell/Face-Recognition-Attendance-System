
import numpy as np
class FaceMatcher:

    @staticmethod
    def cosine_similarity(embedding1, embedding2):

        embedding1 = np.asarray(embedding1, dtype=np.float32)
        embedding2 = np.asarray(embedding2, dtype=np.float32)

        similarity = np.dot(embedding1, embedding2) / (
            np.linalg.norm(embedding1) *
            np.linalg.norm(embedding2)
        )
        similarity = np.clip(similarity, -1.0, 1.0)
        return float(similarity)

    def compare(self, embedding1, embedding2):
        return self.cosine_similarity(
            embedding1,
            embedding2
        )

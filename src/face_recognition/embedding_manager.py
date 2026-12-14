


import numpy as np
class EmbeddingManager:

    def __init__(self, embedding_size=512):
        self.embedding_size = embedding_size

    def validate(self, embedding):
        embedding = np.asarray(embedding, dtype=np.float32)

        if embedding.shape != (self.embedding_size,):
            raise ValueError(
                f"Expected shape ({self.embedding_size},), "
                f"got {embedding.shape}"
            )

        if not np.all(np.isfinite(embedding)):
            raise ValueError("Embedding contains invalid values")

        if np.linalg.norm(embedding) == 0:
            raise ValueError("Embedding cannot be zero")

        return embedding

    def serialize(self, embedding):
        embedding = self.validate(embedding)

        return embedding.tobytes()

    def deserialize(self, embedding_bytes):
        embedding = np.frombuffer(
            embedding_bytes,
            dtype=np.float32
        )

        return self.validate(embedding.copy())

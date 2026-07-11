import numpy as np
from sentence_transformers import SentenceTransformer

# translate model
MODEL_NAME = "intfloat/multilingual-e5-small"


class E5Embedder:
    """Multilingual embedding model.

    E5 models expect prefixes:
    - passage: for documents
    - query: for user search
    """

    def __init__(self, model_name: str = MODEL_NAME):
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.dimension=384 # e5-small dimension
        

    def encode_passages(self, texts: list[str]) -> np.ndarray:
        # import passages from file
        texts = [f"passage: {text}" for text in texts]
        vectors = self.model.encode(
            texts,
            normalize_embeddings=True,
            show_progress_bar=True,
            batch_size=64,
        )
        return np.asarray(vectors, dtype="float32").tolist()

    def encode_query(self, query: str) -> np.ndarray:
        vector = self.model.encode(
            [f"query: {query}"],
            normalize_embeddings=True,
        )
        return np.asarray(vector[0], dtype="float32").tolist()
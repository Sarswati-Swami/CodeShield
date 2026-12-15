import os

from sentence_transformers import SentenceTransformer


class EmbeddingService:

    def __init__(
        self,
        model_name="all-MiniLM-L6-v2"
    ):

        # The embedding model is downloaded from Hugging Face, not Gemini.
        # Load from the local cache so GEMINI_API_KEY is not incorrectly
        # sent or used as an Hugging Face authentication token.
        os.environ.setdefault("HF_HUB_OFFLINE", "1")
        os.environ.setdefault("TRANSFORMERS_OFFLINE", "1")

        try:
            self.model = SentenceTransformer(
                model_name,
                local_files_only=True
            )
        except Exception as error:
            raise RuntimeError(
                f"Embedding model '{model_name}' is not available in the local "
                "Hugging Face cache. Download it once with an internet-enabled "
                "environment before starting the application."
            ) from error

    def generate_embeddings(self, chunks):

        if not chunks:
            return []

        embeddings = self.model.encode(
            chunks,
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embeddings

    def generate_query_embedding(self, query):

        embedding = self.model.encode(
            [query],
            convert_to_numpy=True,
            normalize_embeddings=True
        )

        return embedding[0]

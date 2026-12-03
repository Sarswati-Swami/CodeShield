
from services.embedding_service import EmbeddingService
from services.vector_store import VectorStore
from services import huggingface_config

class RetrievalService:

    def __init__(self):

        self.embedding_service = EmbeddingService()

        self.vector_store = VectorStore()

    def retrieve_guidelines(self, query, top_k=3):

        # Convert user query into embedding
        query_embedding = (
            self.embedding_service
            .generate_query_embedding(query)
        )

        collection = self.vector_store.collection

        total_documents = collection.count()

        if total_documents == 0:
            return []

        # Retrieve relevant knowledge
        results = collection.query(
            query_embeddings=[query_embedding.tolist()],
            n_results=min(top_k, total_documents),
            include=["documents", "metadatas", "distances"]
        )

        retrieved_documents = []

        for document, metadata, distance in zip(
            results["documents"][0],
            results["metadatas"][0],
            results["distances"][0]
        ):

            retrieved_documents.append({
                "content": document,
                "metadata": metadata,
                "distance": distance
            })

        return retrieved_documents

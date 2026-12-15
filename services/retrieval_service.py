from services.embedding_service import EmbeddingService
from services.vector_store import VectorStore
from agents.remediation_agent import RemediationAgent
from database import db
from models import RemediationResult
import logging

logger = logging.getLogger(__name__)

remediation_agent = RemediationAgent()


def generate_finding_remediation(
    finding,
    code_snippet,
    retrieved_context
):

    return remediation_agent.generate_remediation(
        finding=finding,
        code_snippet=code_snippet,
        rag_context=retrieved_context
    )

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

    def retrieve(self, query, top_k=3):
        """Compatibility method for conversational RAG retrieval."""
        return self.retrieve_guidelines(query, top_k=top_k)

    def save_remediation_result(self, finding, result):
        """
        Save or update generated remediation in PostgreSQL.
        """

        if not isinstance(result, dict):
            return False

        if result.get("status") != "success":
            return False

        if isinstance(finding, dict):
            finding_id = finding.get("id")
        else:
            finding_id = getattr(finding, "id", None)

        if not finding_id:
            return False

        try:
            # Check whether remediation already exists
            record = RemediationResult.query.filter_by(
                finding_id=finding_id
            ).first()

            if record is None:
                record = RemediationResult(
                    finding_id=finding_id,
                    finding_name=result.get(
                        "finding_name", "Unknown Issue"
                    )
                )

            # Store generated remediation
            record.finding_name = result.get(
                "finding_name", "Unknown Issue"
            )

            record.vulnerability_description = result.get(
                "vulnerability_description"
            )

            record.root_cause = result.get("root_cause")

            record.recommended_solution = result.get(
                "recommended_solution"
            )

            record.corrected_code = result.get(
                "corrected_code"
            )

            record.correction_explanation = result.get(
                "correction_explanation"
            )

            record.best_practices = result.get(
                "best_practices", []
            )

            record.owasp_reference = result.get(
                "owasp_reference"
            )

            record.status = "completed"

            db.session.add(record)
            db.session.commit()

            return True

        except Exception:
            db.session.rollback()
            logger.exception(
                "Failed to save remediation result."
            )
            return False

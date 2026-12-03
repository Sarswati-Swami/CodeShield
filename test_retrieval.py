
from services.retrieval_service import RetrievalService


retriever = RetrievalService()


def get_security_recommendations(vulnerability):

    query = (
        f"Explain and fix {vulnerability} "
        "in secure Python and Java programming."
    )

    guidelines = retriever.retrieve_guidelines(
        query,
        top_k=3
    )

    return guidelines
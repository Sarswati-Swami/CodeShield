
from services.retrieval_service import RetrievalService


class RAGEnricher:

    def __init__(self):
        self.retriever = RetrievalService()

        # Store retrieved results to avoid repeated searches
        self.cache = {}

    def normalize_issue(self, finding):

        issue = (
                finding.get("cwe")
                or finding.get("issue")
                or finding.get("issue_type")
                or finding.get("vulnerability")
                or finding.get("type")
                or "Unknown Issue"
        )

        issue = str(issue).strip().lower()

        aliases = {
            "hardcoded password": "hardcoded credentials",
            "hardcoded passwords": "hardcoded credentials",
            "hardcoded credential": "hardcoded credentials",
            "sql injection vulnerability": "sql injection"
        }

        return aliases.get(issue, issue)

    def extract_document_content(self, document):

        # Handle dictionary results
        if isinstance(document, dict):
            content = (
                document.get("page_content")
                or document.get("content")
                or document.get("text")
                or ""
            )

            metadata = document.get("metadata", {})

            if not metadata:
                metadata = document

        # Handle LangChain Document objects
        else:
            content = getattr(
                document, "page_content", str(document)
            )

            metadata = getattr(
                document, "metadata", {}
            )

        source = (
            metadata.get("source")
            or metadata.get("url")
            or metadata.get("file")
            or metadata.get("title")
        )

        return {
            "content": content,
            "source": source,
            "recommendation": (
                    metadata.get("recommended_correction")
                    or metadata.get("recommendation")
                    or metadata.get("fix")
            )
        }

    def enrich_findings(self, findings, language):

        enriched_findings = []
        recommendations = {}

        for finding in findings:

            issue_key = self.normalize_issue(finding)

            # Reuse cached RAG results for the same issue
            if issue_key not in self.cache:
                issue_label = (
                    finding.get("issue")
                    or finding.get("issue_type")
                    or finding.get("vulnerability")
                    or issue_key
                )

                query = (
                    f"{language} programming. "
                    f"Issue: {issue_label}. "
                    f"Description: "
                    f"{finding.get('description', '')}. "
                    f"Find explanation, secure coding guidelines "
                    f"and recommended correction."
                )

                guidelines = self.retriever.retrieve_guidelines(
                    query,
                    top_k=3
                )

                documents = [
                    self.extract_document_content(doc)
                    for doc in (guidelines or [])
                ]

                self.cache[issue_key] = documents

            documents = self.cache[issue_key]

            # Collect relevant source references
            sources = list(dict.fromkeys(
                doc["source"]
                for doc in documents
                if doc["source"]
            ))

            # Build explanation from the original finding
            explanation = (
                finding.get("description")
                or finding.get("message")
                or f"Detected issue: {issue_key}"
            )

            # Use an existing correction if available
            correction = (
                finding.get("recommendation")
                or finding.get("fix")
                or finding.get("suggestion")
            )

            # Extract corrections from retrieved guidelines
            if not correction:
                for doc in documents:
                    metadata = {}

                    # Retrieve metadata from the original result
                    # when available through the cached document.
                    # Guideline content is also attached below.
                    if doc["content"]:
                        metadata["content"] = doc["content"]

                correction = (
                        finding.get("recommendation")
                        or finding.get("fix")
                        or finding.get("suggestion")
                        or next(
                    (
                        doc["recommendation"]
                        for doc in documents
                        if doc.get("recommendation")
                    ),
                    None
                )
                )

                if not correction:
                    correction = (
                        "Consult the retrieved guidelines for the "
                        "appropriate correction."
                    )

            # Generate one recommendation per issue
            if issue_key not in recommendations:

                recommendations[issue_key] = {
                    "recommendation_id": len(recommendations) + 1,
                    "issue": issue_key,
                    "recommended_correction": correction,
                    "source_references": sources
                }

            recommendation = recommendations[issue_key]

            # Attach RAG information to finding
            enriched_finding = finding.copy()

            enriched_finding["explanation"] = explanation

            enriched_finding["guideline_context"] = [
                doc["content"]
                for doc in documents
                if doc["content"]
            ]

            enriched_finding["recommendation_id"] = (
                recommendation["recommendation_id"]
            )

            enriched_finding["recommended_correction"] = (
                recommendation["recommended_correction"]
            )

            enriched_finding["source_references"] = sources

            enriched_findings.append(enriched_finding)

        return {
            "findings": enriched_findings,
            "recommendations": list(recommendations.values())
        }

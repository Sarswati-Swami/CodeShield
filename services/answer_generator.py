
def generate_security_recommendation(finding):

    rule_id = finding.get("rule_id", "")

    # Identify the vulnerability
    remediation = SECURITY_REMEDIATIONS.get(rule_id, {})

    issue_type = (
        remediation.get("issue_type")
        or finding.get("vulnerability")
        or finding.get("message")
        or "Unknown Security Issue"
    )

    # Retrieve relevant security documents
    retrieval = retrieve_security_guidelines(
        finding,
        issue_type
    )

    guidelines, references = extract_guideline_details(
        retrieval["guidelines"]
    )

    # Prepare explanation
    explanation = remediation.get(
        "explanation",
        finding.get("message", "Potential security issue detected.")
    )

    recommendation = remediation.get(
        "recommendation",
        "Review the detected code and apply the secure coding guidance."
    )

    secure_example = remediation.get(
        "secure_example"
    )

    # Include retrieved guidance in the finding
    retrieved_guidance = [
        item["content"]
        for item in guidelines
        if item["content"]
    ]

    # Final enriched finding
    return {
        **finding,

        "agent": "SecurityAgent",

        "issue_type": issue_type,

        "description": explanation,

        "recommendation": recommendation,

        "secure_example": secure_example,

        "retrieval_status": retrieval["status"],

        "retrieved_guidance": retrieved_guidance,

        "reference": references,

        "retrieval_error": retrieval.get("message")
    }




SECURITY_REMEDIATIONS = {

    "B608": {
        "issue_type": "SQL Injection",
        "explanation": (
            "The code may construct an SQL query using "
            "string formatting or concatenation. If untrusted "
            "user input reaches the query, an attacker may "
            "change the intended SQL command."
        ),
        "recommendation": (
            "Use parameterized SQL queries instead of "
            "building SQL statements through string "
            "concatenation or formatting."
        ),
        "secure_example": (
            'cursor.execute("SELECT * FROM users WHERE id = ?", '
            '(user_id,))'
        )
    },

    "B105": {
        "issue_type": "Hardcoded Password",
        "explanation": (
            "A password-like value appears to be stored "
            "directly in the source code. This may expose "
            "credentials if the source code is shared or leaked."
        ),
        "recommendation": (
            "Remove credentials from source code. Use a "
            "secure secret manager or protected environment "
            "configuration."
        ),
        "secure_example": (
            'password = os.environ.get("DB_PASSWORD")'
        )
    },

    "B324": {
        "issue_type": "Weak Cryptography",
        "explanation": (
            "The code uses a potentially weak cryptographic "
            "hash function. This may be unsuitable for "
            "security-sensitive operations."
        ),
        "recommendation": (
            "Use a modern cryptographic algorithm appropriate "
            "for the purpose. For password storage, use a "
            "dedicated password-hashing algorithm such as "
            "Argon2id, bcrypt or scrypt."
        ),
        "secure_example": (
            "Use a vetted password-hashing library for "
            "password storage."
        )
    }
}

from services.retrieval_service import RetrievalService


retriever = RetrievalService()


def build_security_query(finding, issue_type):

    language = finding.get("language", "Python")

    description = finding.get(
        "message",
        finding.get("description", "")
    )

    return (
        f"Security vulnerability: {issue_type}. "
        f"Programming language: {language}. "
        f"Finding details: {description}. "
        f"Explain the vulnerability, its security impact, "
        f"secure coding practices, prevention techniques, "
        f"and relevant OWASP recommendations."
    )


def retrieve_security_guidelines(finding, issue_type):

    query = build_security_query(finding, issue_type)

    try:
        guidelines = retriever.retrieve_guidelines(
            query,
            top_k=3
        )

        return {
            "status": "success",
            "query": query,
            "guidelines": guidelines or []
        }

    except Exception as e:

        return {
            "status": "error",
            "query": query,
            "guidelines": [],
            "message": str(e)

        }

def extract_guideline_details(guidelines):

    details = []
    references = []

    for item in guidelines:

        # Support LangChain-style Document objects
        if hasattr(item, "page_content"):

            content = item.page_content
            metadata = item.metadata or {}

        # Support dictionary results
        elif isinstance(item, dict):

            content = (
                item.get("page_content")
                or item.get("content")
                or item.get("text")
                or ""
            )

            metadata = item.get("metadata", {})

        else:
            continue

        source = (
            metadata.get("source")
            or metadata.get("file_path")
            or metadata.get("title")
            or metadata.get("url")
        )

        details.append({
            "content": content,
            "source": source,
            "page": metadata.get("page"),
            "url": metadata.get("url"),
            "title": metadata.get("title")
        })

        if source or metadata.get("url"):

            references.append({
                "source": source,
                "title": metadata.get("title"),
                "url": metadata.get("url"),
                "page": metadata.get("page")
            })

    return details, references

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


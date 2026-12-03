
from services.security_recommendation_service import (
    generate_security_recommendation
)

test_finding = {
    "tool": "Bandit",
    "language": "Python",
    "rule_id": "B608",
    "vulnerability": "Possible SQL Injection",
    "message": "Possible SQL injection vector",
    "file": "uploads/database.py",
    "line": 25,
    "severity": "High",
    "confidence": "High",
    "owasp_category": "A05:2025"
}

result = generate_security_recommendation(test_finding)

print("\n===== SECURITY RAG RESULT =====")

print("Agent:", result["agent"])
print("Issue:", result["issue_type"])
print("Description:", result["description"])
print("OWASP:", result["owasp_category"])
print("Severity:", result["severity"])
print("File:", result["file"])
print("Line:", result["line"])

print("\nRecommendation:")
print(result["recommendation"])

print("\nRetrieved Guidelines:")
for guideline in result["retrieved_guidance"]:
    print(guideline[:500])

print("\nReferences:")
for reference in result["reference"]:
    print(reference)

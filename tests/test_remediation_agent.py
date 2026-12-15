import json
import sys
from pathlib import Path
from types import SimpleNamespace

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from agents.remediation_agent import RemediationAgent


class FakeModels:
    def generate_content(self, **kwargs):
        return SimpleNamespace(text=json.dumps({
            "finding_name": "SQL Injection",
            "vulnerability_description": "Unsafe SQL query construction.",
            "root_cause": "Input is concatenated into a query.",
            "recommended_solution": "Use parameterized queries.",
            "corrected_code": "cursor.execute(sql, (username,))",
            "correction_explanation": "Parameters keep data separate from SQL.",
            "best_practices": ["Use parameterized queries."],
            "owasp_reference": "Not specified."
        }))


def test_remediation_agent():

    agent = RemediationAgent()
    agent.client = SimpleNamespace(models=FakeModels())

    finding = {
        "issue_type": "SQL Injection",
        "severity": "High",
        "description": (
            "User input is directly concatenated "
            "into an SQL query."
        ),
        "line_number": 8,
        "file_name": "test_security.py",
        "agent": "Security Analysis Agent",
        "owasp": "A05:2025 - Injection"
    }

    original_code = """
query = "SELECT * FROM users WHERE name = '" + username + "'"
cursor.execute(query)
"""

    result = agent.generate_remediation(
        finding=finding,
        code_snippet=original_code
    )

    assert result["status"] == "success"
    assert result["corrected_code"] == "cursor.execute(sql, (username,))"

    print("\n========== REMEDIATION RESULT ==========")

    if result["status"] == "success":
        print("Finding:", result["finding_name"])
        print("Root Cause:", result["root_cause"])
        print("Solution:", result["recommended_solution"])

        print("\nCorrected Code:")
        print(result["corrected_code"])

        print("\nExplanation:")
        print(result["correction_explanation"])

        print("\nBest Practices:")
        for practice in result["best_practices"]:
            print("-", practice)

        print("OWASP:", result["owasp_reference"])

    else:
        print("ERROR:", result["message"])


if __name__ == "__main__":
    test_remediation_agent()

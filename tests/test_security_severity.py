import pytest

from services.security_severity_service import classify_security_finding


@pytest.mark.parametrize(
    "finding",
    [
        {"tool": "Bandit", "rule_id": "B608", "severity": "MEDIUM"},
        {
            "tool": "SpotBugs + FindSecBugs",
            "rule_id": "SQL_INJECTION_JDBC",
            "priority": 2,
        },
        {"tool": "Other Scanner", "cwe": "CWE-89", "severity": "LOW"},
    ],
)
def test_sql_injection_is_classified_as_critical(finding):
    classified = classify_security_finding(finding)

    assert classified["severity"] == "Critical"


def test_non_sql_injection_keeps_scanner_severity():
    classified = classify_security_finding(
        {"tool": "Bandit", "rule_id": "B105", "severity": "LOW"}
    )

    assert classified["severity"] == "Low"

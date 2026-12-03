
from services.security_severity_service import (
    classify_all_security_findings,
    calculate_security_score,
    generate_severity_summary
)


test_findings = [

    {
        "tool": "Bandit",
        "rule_id": "B608",
        "severity": "HIGH",
        "confidence": "HIGH"
    },

    {
        "tool": "Bandit",
        "rule_id": "B105",
        "severity": "LOW",
        "confidence": "MEDIUM"
    },

    {
        "tool": "PMD",
        "rule_id": "HardCodedCryptoKey",
        "priority": 2
    },

    {
        "tool": "SpotBugs + FindSecBugs",
        "rule_id": "SQL_INJECTION_JDBC",
        "priority": 1
    }

]


classified = classify_all_security_findings(
    test_findings
)

summary = generate_severity_summary(classified)

score = calculate_security_score(classified)


print("\n===== SECURITY SEVERITY REPORT =====")

print("Severity Summary:", summary)

print("Security Score:", score)

for finding in classified:

    print("\n-----------------------")

    print("Rule:", finding["rule_id"])

    print("Severity:", finding["severity"])

    print("Confidence:", finding["confidence"])

    print("Score:", finding["severity_score"])

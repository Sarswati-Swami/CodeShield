
from services.owasp_mapper import (
    map_all_findings
)


test_findings = [

    {
        "tool": "Bandit",
        "rule_id": "B608",
        "vulnerability": "Possible SQL Injection",
        "severity": "MEDIUM",
        "line": 15
    },

    {
        "tool": "Bandit",
        "rule_id": "B105",
        "vulnerability": "Hardcoded Password",
        "severity": "LOW",
        "line": 5
    },

    {
        "tool": "Bandit",
        "rule_id": "B324",
        "vulnerability": "Weak Cryptographic Hash",
        "severity": "HIGH",
        "line": 20
    },

    {
        "tool": "PMD",
        "rule_id": "HardCodedCryptoKey",
        "vulnerability": "Hardcoded Crypto Key",
        "severity": "HIGH",
        "line": 10
    },

    {
        "tool": "Bandit",
        "rule_id": "UNKNOWN_RULE",
        "vulnerability": "Unknown Issue",
        "severity": "LOW",
        "line": 25
    }

]


mapped_results = map_all_findings(test_findings)


print("\n===== OWASP MAPPING RESULTS =====")

for issue in mapped_results:

    print("\n----------------------------")

    print("Tool:", issue["tool"])
    print("Rule ID:", issue["rule_id"])

    print(
        "OWASP Category:",
        issue["owasp_category"]
    )

    print(
        "Category Name:",
        issue["owasp_category_name"]
    )

    print(
        "Mapping Status:",
        issue["mapping_status"]
    )

    print("CWE:", issue["cwe"])

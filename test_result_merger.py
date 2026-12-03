
from orchestration.result_merger import merge_findings

quality = [
    {
        "issue": "Unused Variable",
        "severity": "Low"
    },
    {
        "issue": "High Complexity",
        "severity": "Medium"
    }
]

security = [
    {
        "issue": "SQL Injection",
        "severity": "Critical"
    },
    {
        "issue": "Hardcoded Password",
        "severity": "High"
    }
]

result = merge_findings(quality, security)

for finding in result:
    print(
        finding["severity"],
        "-",
        finding["issue"]
    )

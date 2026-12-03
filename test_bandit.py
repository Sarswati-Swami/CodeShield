
from services.bandit_service import scan_python_security

file_path = "uploads/test_security.py"

report = scan_python_security(file_path)

print("\n===== BANDIT SECURITY SCAN =====")

print("Status:", report["status"])

print(
    "Total vulnerabilities:",
    report.get("total_vulnerabilities", 0)
)

for issue in report.get("results", []):

    print("\n-------------------------")

    print("Rule ID:", issue["rule_id"])
    print("Vulnerability:", issue["vulnerability"])
    print("Message:", issue["message"])
    print("Line:", issue["line"])
    print("Severity:", issue["severity"])
    print("Confidence:", issue["confidence"])

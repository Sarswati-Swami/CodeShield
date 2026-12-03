
import os
from pprint import pprint

from agents.security_vulnerability_agent import SecurityAnalysisAgent

file_path = os.path.abspath(
    "uploads/TestSecurity.java"
)

print("\n========== JAVA SECURITY TEST ==========")

print("File path:", file_path)
print("File exists:", os.path.exists(file_path))

if not os.path.exists(file_path):
    print("ERROR: Java test file not found.")
    raise SystemExit(1)

result = SecurityAnalysisAgent(
    file_path=file_path,
    language="java"
)

print("\n========== SECURITY ANALYSIS REPORT ==========")

print("Status:", result.get("status"))

print(
    "Total Vulnerabilities:",
    result.get("total_vulnerabilities", 0)
)

print("\nSeverity Summary:")
pprint(result.get("severity_summary", {}))

print("\nSecurity Score:")
print(result.get("security_score"))

print("\nOWASP Mapped:", result.get("mapped_count", 0))
print("OWASP Unmapped:", result.get("unmapped_count", 0))

print("\n========== DETECTED FINDINGS ==========")

for finding in result.get("results", []):
    print("\n------------------------------")
    print("Tool:", finding.get("tool"))
    print("Issue:", finding.get("issue_type", finding.get("type")))
    print("Severity:", finding.get("severity"))
    print("Line:", finding.get("line"))
    print("OWASP:", finding.get("owasp_category"))
    print("Description:", finding.get("description", finding.get("message")))
    print("Recommendation:", finding.get("recommendation"))

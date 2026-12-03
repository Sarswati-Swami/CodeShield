
from pathlib import Path
from pprint import pprint

from agents.security_vulnerability_agent import SecurityAnalysisAgent

file_path = str(
    Path(__file__).resolve().parent / "uploads" / "test_security.py"
)

result = SecurityAnalysisAgent(
    file_path=file_path,
    language="python"
)

print("\n========== SECURITY AGENT TEST ==========")

pprint(result)

print("\nTotal vulnerabilities:",
      result.get("total_vulnerabilities", 0))

print("\nSeverity summary:")
pprint(result.get("severity_summary", {}))

print("\nDetected findings:")

for finding in result.get("results", []):
    pprint(finding)

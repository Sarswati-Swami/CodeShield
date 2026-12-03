
from orchestration.orchestrator import InspectionOrchestrator

orchestrator = InspectionOrchestrator()

result = orchestrator.inspect(
    file_path="uploads/security_errors.py",
    language="python"
)

print("\n========== INSPECTION REPORT ==========")

print("Status:", result["status"])

print("Total Findings:", result["total_findings"])

print("Severity Summary:", result["severity_summary"])

for finding in result["findings"]:

    print("\nAgent:", finding.get("agent"))

    print("Issue:", finding.get("issue", finding.get("type")))

    print("Severity:", finding.get("severity"))

    print("Description:", finding.get("message", finding.get("description")))

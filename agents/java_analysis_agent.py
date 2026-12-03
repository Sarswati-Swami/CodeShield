
import os

from services.pmd_service import analyze_java
from services.checkstyle_service import analyze_checkstyle

from services.severity_service import (
    score_finding,
    calculate_overall_score
)


class JavaCodeAnalysisAgent:

    def analyze(self, file_path):

        # Step 1: Validate file
        if not os.path.isfile(file_path):
            return {
                "status": "error",
                "message": "Java file not found"
            }

        if not file_path.lower().endswith(".java"):
            return {
                "status": "error",
                "message": "Only Java files are supported"
            }

        # Step 2: Execute PMD
        pmd_results = analyze_java(file_path)

        # Step 3: Execute Checkstyle
        checkstyle_results = analyze_checkstyle(file_path)

        # Step 4: Combine findings
        findings = []

        for result in [pmd_results, checkstyle_results]:

            if result.get("status") == "success":
                findings.extend(result.get("findings", []))

        # Step 5: Apply severity scoring
        scored_findings = [
            score_finding(issue)
            for issue in findings
        ]

        # Step 6: Calculate overall score
        overall_score = calculate_overall_score(
            scored_findings
        )

        # Step 7: Calculate summary
        summary = {

            "total_issues": len(scored_findings),

            "critical": sum(
                1 for x in scored_findings
                if x.get("severity") == "Critical"
            ),

            "high": sum(
                1 for x in scored_findings
                if x.get("severity") == "High"
            ),

            "medium": sum(
                1 for x in scored_findings
                if x.get("severity") == "Medium"
            ),

            "low": sum(
                1 for x in scored_findings
                if x.get("severity") == "Low"
            )
        }

        # Step 8: Check analysis status
        successful = all(
            result.get("status") == "success"
            for result in [pmd_results, checkstyle_results]
        )

        # Step 9: Generate final report
        return {

            "agent": "Java Code Analysis Agent",

            "language": "Java",

            "status": "completed" if successful else "partial",

            "severity_summary": {
            "critical": sum(
                 1 for x in scored_findings
                 if x["severity"] == "Critical"
            ),
            "high": sum(
                 1 for x in scored_findings
                 if x["severity"] == "High"
            ),
            "medium": sum(
                 1 for x in scored_findings
                 if x["severity"] == "Medium"
            ),
            "low": sum(
                 1 for x in scored_findings
                 if x["severity"] == "Low"
            )
            },
            "overall_score": overall_score,

            "pmd_analysis": pmd_results,

            "checkstyle_analysis": checkstyle_results,

            "issues": scored_findings

        }


# Step 10: Test Agent
if __name__ == "__main__":

    import json

    agent = JavaCodeAnalysisAgent()

    result = agent.analyze("uploads/Test.java")

    print(json.dumps(result, indent=4))

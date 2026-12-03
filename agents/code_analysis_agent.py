from services.pylint_service import analyze_python
from services.radon_service import check_complexity
from services.ast_service import analyze_ast
from services.severity_service import (
    score_finding,
    calculate_overall_score,
    calculate_severity,
    calculate_maintainability_severity,
    get_severity_score
)

import os
import json


class CodeAnalysisAgent:

    def analyze(self, file_path):

        # Step 1: Validate file
        if not os.path.isfile(file_path):
            return {
                "status": "error",
                "message": "Python file not found"
            }

        if not file_path.endswith(".py"):
            return {
                "status": "error",
                "message": "Only Python files are supported"
            }

        # Step 2: Read source code
        with open(file_path, "r", encoding="utf-8") as file:
            source_code = file.read()

        # Step 3: Pylint analysis
        pylint_results = analyze_python(file_path)

        # Step 4: Radon analysis
        radon_results = check_complexity(source_code)

        # Step 5: AST analysis
        ast_results = analyze_ast(source_code)

        # Step 6: Collect and score all findings
        # Step 6A: Collect Pylint findings
        findings = []

        if pylint_results.get("status") == "success":
            findings = pylint_results.get("findings", [])

        # Apply severity scoring to Pylint findings
        scored_findings = [
            score_finding(issue)
            for issue in findings
        ]

        # Add Radon complexity findings
        if radon_results.get("status") == "success":

            for block in radon_results.get(
                    "cyclomatic_complexity", []
            ):
                severity = calculate_severity(
                    block["complexity"]
                )

                scored_findings.append({
                    "tool": "Radon",
                    "type": "Cyclomatic Complexity",
                    "message": (
                        f"Function {block['function']} "
                        f"has complexity {block['complexity']}"
                    ),
                    "line": block["line"],
                    "severity": severity,
                    "severity_score": get_severity_score(severity)
                })

            # Assess maintainability
            mi = radon_results.get("maintainability_index")

            if mi is not None:

                severity = calculate_maintainability_severity(mi)

                if severity in ["Critical", "High", "Medium"]:
                    scored_findings.append({
                        "tool": "Radon",
                        "type": "Low Maintainability Index",
                        "message": f"Maintainability Index is {mi}",
                        "severity": severity,
                        "severity_score": get_severity_score(severity)
                    })

        # Step 7: Calculate overall score
        overall_score = calculate_overall_score(scored_findings)

        # Step 8: Generate final report
        report = {
            "agent": "Code Analysis Agent",
            "language": "Python",
            "status": "completed",

            "summary": {
                "total_issues": len(scored_findings),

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

            "pylint_analysis": pylint_results,
            "radon_analysis": radon_results,
            "ast_analysis": ast_results,

            "issues": scored_findings
        }

        return report

# Independent testing
if __name__ == "__main__":

    agent = CodeAnalysisAgent()

    result = agent.analyze("uploads/test.py")

    print(json.dumps(result, indent=4))
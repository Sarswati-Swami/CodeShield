
import subprocess
import json
import sys
import os


def scan_python_security(file_path):

    # Check whether the file exists
    if not os.path.isfile(file_path):
        return {
            "status": "error",
            "message": "Python file not found",
            "results": []
        }

    try:
        # Execute Bandit static security scanner
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "bandit",
                "-f",
                "json",
                "-q",
                file_path
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False
        )

        # Convert JSON output into Python dictionary
        report = json.loads(result.stdout)

        findings = []

        # Extract security findings
        for issue in report.get("results", []):

            findings.append({
                "tool": "Bandit",
                "language": "Python",
                "rule_id": issue.get("test_id"),
                "vulnerability": issue.get("test_name"),
                "message": issue.get("issue_text"),
                "file": issue.get("filename"),
                "line": issue.get("line_number"),
                "severity": issue.get("issue_severity"),
                "confidence": issue.get("issue_confidence"),
                "code": issue.get("code"),
                "more_info": issue.get("more_info")
            })

        return {
            "status": "success",
            "total_vulnerabilities": len(findings),
            "results": findings
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Bandit scanning timed out",
            "results": []
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": result.stderr or "Invalid Bandit JSON output",
            "results": []
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "results": []
        }


import subprocess
import json
import os
from pathlib import Path


PMD_PATH = os.getenv(
    "PMD_PATH",
    str(
        Path(__file__).resolve().parent.parent
        / "tools"
        / "pmd-bin-7.29.0"
        / "bin"
        / "pmd.bat"
    )
)


def scan_with_pmd(file_path):

    if not os.path.isfile(file_path):
        return {
            "status": "error",
            "message": "Java source file not found",
            "results": []
        }

    if not os.path.isfile(PMD_PATH):
        return {
            "status": "error",
            "message": "PMD executable not found",
            "results": []
        }

    try:
        result = subprocess.run(
            [
                PMD_PATH,
                "check",
                "-d",
                file_path,
                "-R",
                "category/java/security.xml",
                "-f",
                "json"
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False
        )

        # Parse PMD JSON output
        report = json.loads(result.stdout)

        findings = []

        for file_result in report.get("files", []):

            for issue in file_result.get("violations", []):

                findings.append({
                    "tool": "PMD",
                    "rule_id": issue.get("rule"),
                    "vulnerability": issue.get("rule"),
                    "message": issue.get("description"),
                    "file": file_result.get("filename"),
                    "line": issue.get("beginline"),
                    "priority": issue.get("priority")
                })

        return {
            "status": "success",
            "total_vulnerabilities": len(findings),
            "results": findings
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "PMD scanning timed out",
            "results": []
        }

    except json.JSONDecodeError:
        return {
            "status": "error",
            "message": result.stderr or "Invalid PMD JSON output",
            "results": []
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "results": []
        }

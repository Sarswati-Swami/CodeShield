import subprocess
import json
import os


PMD_PATH = os.getenv(
    "PMD_PATH",
    "tools/pmd/bin/pmd.bat"
)


def analyze_java(file_path):

    try:

        result = subprocess.run(
            [
                PMD_PATH,
                "check",
                "-d", file_path,
                "-R",
                "category/java/bestpractices.xml,category/java/design.xml,category/java/errorprone.xml",
                "-f", "json"
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False
        )

        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError:
            return {
                "status": "error",
                "message": "Unable to parse PMD JSON output",
                "details": result.stderr
            }

        findings = []

        for file_result in data.get("files", []):

            for violation in file_result.get("violations", []):

                priority = violation.get("priority", 3)

                if priority == 1:
                    severity = "High"
                elif priority == 2:
                    severity = "Medium"
                else:
                    severity = "Low"

                findings.append({

                    "tool": "PMD",

                    "type": violation.get("rule"),

                    "message": violation.get("description"),

                    "line": violation.get("beginline"),

                    "end_line": violation.get("endline"),

                    "severity": severity,

                    "priority": priority

                })

        return {
            "status": "success",
            "total_issues": len(findings),
            "findings": findings
        }

    except subprocess.TimeoutExpired:

        return {
            "status": "error",
            "message": "PMD analysis timed out"
        }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }
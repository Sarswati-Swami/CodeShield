import subprocess
import xml.etree.ElementTree as ET
import os


CHECKSTYLE_JAR = os.getenv(
    "CHECKSTYLE_JAR",
    "tools/checkstyle/checkstyle.jar"
)


def analyze_checkstyle(file_path):

    try:

        result = subprocess.run(
            [
                "java",
                "-jar",
                CHECKSTYLE_JAR,
                "-c",
                "/google_checks.xml",
                "-f",
                "xml",
                file_path
            ],
            capture_output=True,
            text=True,
            timeout=60,
            check=False
        )

        try:

            root = ET.fromstring(result.stdout)

        except ET.ParseError:

            return {
                "status": "error",
                "message": "Unable to parse Checkstyle XML output",
                "details": result.stderr
            }

        findings = []

        for file_element in root.findall("file"):

            for error in file_element.findall("error"):

                severity = error.get("severity", "warning")

                if severity == "error":
                    normalized_severity = "High"

                elif severity == "warning":
                    normalized_severity = "Medium"

                else:
                    normalized_severity = "Low"

                findings.append({

                    "tool": "Checkstyle",

                    "type": error.get("source"),

                    "message": error.get("message"),

                    "line": int(error.get("line", 0)),

                    "column": int(error.get("column", 0)),

                    "severity": normalized_severity

                })

        return {

            "status": "success",

            "total_issues": len(findings),

            "findings": findings

        }

    except subprocess.TimeoutExpired:

        return {
            "status": "error",
            "message": "Checkstyle analysis timed out"
        }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }
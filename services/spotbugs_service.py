
import subprocess
import os
import xml.etree.ElementTree as ET
from pathlib import Path


SPOTBUGS_PATH = os.getenv(
    "SPOTBUGS_PATH",
    str(
        Path(__file__).resolve().parent.parent
        / "tools"
        / "spotbugs-4.10.5"
        / "bin"
        / "spotbugs.bat"
    )
)

FINDSECBUGS_PLUGIN = os.getenv(
    "FINDSECBUGS_PLUGIN",
    str(
        Path(__file__).resolve().parent.parent
        / "tools"
        / "findsecbugs"
        / "findsecbugs-plugin.jar"
    )
)


def scan_with_spotbugs(classes_dir, report_path):

    if not os.path.isfile(SPOTBUGS_PATH):
        return {
            "status": "error",
            "message": "SpotBugs executable not found",
            "results": []
        }

    if not os.path.isdir(classes_dir):
        return {
            "status": "error",
            "message": "Compiled classes directory not found",
            "results": []
        }

    try:
        command = [
            SPOTBUGS_PATH,
            "-textui",
            "-effort:max",
            "-low",
            "-xml:withMessages",
            "-output",
            report_path
        ]

        if os.path.isfile(FINDSECBUGS_PLUGIN):
            command.extend(["-pluginList", FINDSECBUGS_PLUGIN])

        command.append(classes_dir)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=60,
            check=False
        )

        if not os.path.isfile(report_path):
            return {
                "status": "error",
                "message": result.stderr or
                           "SpotBugs report was not generated",
                "results": []
            }

        tree = ET.parse(report_path)
        root = tree.getroot()
        scanner_name = (
            "SpotBugs + FindSecBugs"
            if os.path.isfile(FINDSECBUGS_PLUGIN)
            else "SpotBugs"
        )

        findings = []

        for bug in root.findall(".//BugInstance"):

            source_line = bug.find("SourceLine")

            short_message = bug.findtext(
                "ShortMessage", default=""
            )

            long_message = bug.findtext(
                "LongMessage", default=""
            )

            findings.append({
                "tool": scanner_name,
                "rule_id": bug.get("type"),
                "category": bug.get("category"),
                "priority": bug.get("priority"),
                "vulnerability": short_message,
                "message": long_message,
                "file": (
                    source_line.get("sourcepath")
                    if source_line is not None else None
                ),
                "line": (
                    source_line.get("start")
                    if source_line is not None else None
                )
            })

        return {
            "status": "success",
            "total_vulnerabilities": len(findings),
            "results": findings
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "SpotBugs scanning timed out",
            "results": []
        }

    except ET.ParseError:
        return {
            "status": "error",
            "message": "Invalid SpotBugs XML report",
            "results": []
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e),
            "results": []
        }

import subprocess
import json
import sys


def analyze_python(file_path):

    try:
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pylint",
                file_path,
                "--output-format=json"
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False
        )

        try:
            findings = json.loads(result.stdout)
        except json.JSONDecodeError:
            findings = []

        return {
            "status": "success",
            "total_issues": len(findings),
            "findings": findings,
            "error": result.stderr if result.returncode not in (0, 4, 8, 16, 32) else None
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Pylint analysis timed out"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
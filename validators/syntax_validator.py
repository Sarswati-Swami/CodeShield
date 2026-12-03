import ast
import os
import re
import shutil
import subprocess
import tempfile


def validate_java(code):

    javac_path = shutil.which("javac")

    if not javac_path:
        return {
            "valid": False,
            "language": "Java",
            "message": "Java compiler not found.",
            "line": None,
            "error": "Install JDK and configure PATH."
        }

    # Find public class name
    match = re.search(
        r'\bpublic\s+(?:final\s+|abstract\s+)?class\s+([A-Za-z_$][\w$]*)',
        code
    )

    class_name = match.group(1) if match else "Main"
    filename = class_name + ".java"

    try:
        with tempfile.TemporaryDirectory() as temp_dir:

            java_file = os.path.join(temp_dir, filename)

            with open(
                java_file,
                "w",
                encoding="utf-8"
            ) as file:
                file.write(code)

            result = subprocess.run(
                [
                    javac_path,
                    "-proc:none",
                    "-Xlint:none",
                    "-d", temp_dir,
                    java_file
                ],
                capture_output=True,
                text=True,
                timeout=10
            )

            if result.returncode == 0:

                return {
                    "valid": True,
                    "language": "Java",
                    "message": "Java compilation validation successful.",
                    "line": None,
                    "error": None
                }

            error_message = result.stderr.strip()

            line_match = re.search(
                r'\.java:(\d+):',
                error_message
            )

            return {
                "valid": False,
                "language": "Java",
                "message": "Java compilation error.",
                "line": int(line_match.group(1)) if line_match else None,
                "error": error_message
            }

    except subprocess.TimeoutExpired:

        return {
            "valid": False,
            "language": "Java",
            "message": "Java validation timed out.",
            "line": None,
            "error": "Compiler exceeded the 10-second timeout."
        }

    except OSError as error:

        return {
            "valid": False,
            "language": "Java",
            "message": "Java validation failed.",
            "line": None,
            "error": str(error)
        }

def validate_python(code):

    try:
        ast.parse(code)

        return {
            "valid": True,
            "language": "Python",
            "message": "Python syntax is valid.",
            "line": None,
            "error": None
        }

    except SyntaxError as error:

        return {
            "valid": False,
            "language": "Python",
            "message": "Python syntax error.",
            "line": error.lineno,
            "error": error.msg
        }

    except ValueError as error:

        return {
            "valid": False,
            "language": "Python",
            "message": "Invalid Python source code.",
            "line": None,
            "error": str(error)
        }
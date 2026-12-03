
import subprocess
import os
import re
import shutil
import tempfile
import uuid
from pathlib import Path


from services.spotbugs_service import scan_with_spotbugs
from services.pmd_security_service import scan_with_pmd



def compile_java_file(file_path, output_dir):

    file_path = Path(file_path).resolve()

    if not file_path.is_file():
        return {
            "status": "error",
            "message": "Java file not found"
        }

    if file_path.suffix.lower() != ".java":
        return {
            "status": "error",
            "message": "Only Java files are supported"
        }

    javac = shutil.which("javac")

    if not javac:
        return {
            "status": "error",
            "message": "JDK compiler not found. Configure JAVA_HOME and PATH."
        }

    try:
        os.makedirs(output_dir, exist_ok=True)

        source_to_compile = file_path
        source = file_path.read_text(encoding="utf-8")
        source_without_comments = re.sub(
            r"/\*.*?\*/|//[^\r\n]*",
            "",
            source,
            flags=re.DOTALL
        )
        public_type = re.search(
            r"\bpublic\s+(?:(?:abstract|final|sealed|non-sealed|strictfp)\s+)*"
            r"(?:class|interface|enum|record|@interface)\s+"
            r"([A-Za-z_$][\w$]*)\b",
            source_without_comments
        )

        if public_type and public_type.group(1) != file_path.stem:
            source_dir = Path(output_dir).parent
            with tempfile.TemporaryDirectory(
                prefix="java_source_",
                dir=source_dir
            ) as temporary_source_dir:
                source_to_compile = (
                    Path(temporary_source_dir)
                    / f"{public_type.group(1)}.java"
                )
                source_to_compile.write_text(
                    source,
                    encoding="utf-8"
                )
                return _run_javac(
                    javac,
                    source_to_compile,
                    output_dir
                )

        return _run_javac(javac, source_to_compile, output_dir)

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Java compilation timed out"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }


def _run_javac(javac, source_file, output_dir):
    try:
        result = subprocess.run(
            [
                javac,
                "-proc:none",
                "-implicit:none",
                "-d",
                str(output_dir),
                str(source_file)
            ],
            capture_output=True,
            text=True,
            timeout=30,
            check=False
        )

        if result.returncode != 0:
            return {
                "status": "error",
                "message": "Java compilation failed",
                "details": result.stderr
            }

        return {
            "status": "success",
            "message": "Java compilation successful",
            "classes_dir": str(output_dir)
        }

    except subprocess.TimeoutExpired:
        return {
            "status": "error",
            "message": "Java compilation timed out"
        }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
def scan_java_security(file_path):

    all_findings = []

    result = {
        "status": "success",
        "language": "Java",
        "file": os.path.basename(file_path),
        "compilation": {},
        "spotbugs": {},
        "pmd": {},
        "total_vulnerabilities": 0,
        "results": []
    }

    # PMD scans source code directly
    pmd_result = scan_with_pmd(file_path)
    result["pmd"] = pmd_result

    if pmd_result["status"] == "success":
        all_findings.extend(pmd_result["results"])

    # Keep compiled bytecode and the SpotBugs report available after scanning.
    artifacts_dir = (
        Path(__file__).resolve().parent.parent
        / "build"
        / "security-scan-results"
        / f"{Path(file_path).stem}-{uuid.uuid4().hex}"
    )
    classes_dir = artifacts_dir / "classes"
    report_path = artifacts_dir / "spotbugs.xml"
    result["artifacts_dir"] = str(artifacts_dir)

    compilation = compile_java_file(file_path, str(classes_dir))
    result["compilation"] = compilation

    if compilation["status"] == "success":
        spotbugs_result = scan_with_spotbugs(
            str(classes_dir),
            str(report_path)
        )

        result["spotbugs"] = spotbugs_result

        if spotbugs_result["status"] == "success":
            all_findings.extend(spotbugs_result["results"])

    else:
        result["spotbugs"] = {
            "status": "skipped",
            "message": "SpotBugs skipped because compilation failed",
            "results": []
        }

    # Final combined report
    result["results"] = all_findings
    result["total_vulnerabilities"] = len(all_findings)

    # Do not report success if both scanners failed
    if (
        result["pmd"]["status"] != "success"
        and result["spotbugs"]["status"] != "success"
    ):
        result["status"] = "error"

    return result
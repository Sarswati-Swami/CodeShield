from radon.complexity import cc_visit
from radon.metrics import mi_visit


def check_complexity(source_code):

    results = []

    try:
        blocks = cc_visit(source_code)

        for block in blocks:

            results.append({
                "function": block.name,
                "complexity": block.complexity,
                "line": block.lineno,
                "type": block.__class__.__name__
            })

        maintainability = mi_visit(source_code, True)

        return {
            "status": "success",
            "cyclomatic_complexity": results,
            "maintainability_index": round(maintainability, 2)
        }

    except SyntaxError as e:

        return {
            "status": "error",
            "message": str(e)
        }

    except Exception as e:

        return {
            "status": "error",
            "message": str(e)
        }
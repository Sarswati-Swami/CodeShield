import ast


class CodeStructureAnalyzer(ast.NodeVisitor):

    def __init__(self):

        self.functions = []
        self.classes = []
        self.loops = 0
        self.conditions = 0
        self.imports = []
        self.function_calls = 0
        self.max_nesting = 0

        self.current_nesting = 0

    def visit_FunctionDef(self, node):

        self.functions.append({
            "name": node.name,
            "line": node.lineno,
            "arguments": len(node.args.args)
        })

        self.generic_visit(node)

    def visit_AsyncFunctionDef(self, node):

        self.functions.append({
            "name": node.name,
            "line": node.lineno,
            "arguments": len(node.args.args),
            "async": True
        })

        self.generic_visit(node)

    def visit_ClassDef(self, node):

        self.classes.append({
            "name": node.name,
            "line": node.lineno
        })

        self.generic_visit(node)

    def visit_For(self, node):

        self.loops += 1
        self.generic_visit(node)

    def visit_While(self, node):

        self.loops += 1
        self.generic_visit(node)

    def visit_If(self, node):

        self.conditions += 1
        self.current_nesting += 1

        self.max_nesting = max(
            self.max_nesting,
            self.current_nesting
        )

        self.generic_visit(node)

        self.current_nesting -= 1

    def visit_Import(self, node):

        for name in node.names:
            self.imports.append(name.name)

    def visit_ImportFrom(self, node):

        self.imports.append(node.module or "")

    def visit_Call(self, node):

        self.function_calls += 1
        self.generic_visit(node)


def analyze_ast(source_code):

    try:

        tree = ast.parse(source_code)

        analyzer = CodeStructureAnalyzer()

        analyzer.visit(tree)

        return {
            "status": "success",
            "total_functions": len(analyzer.functions),
            "total_classes": len(analyzer.classes),
            "total_loops": analyzer.loops,
            "total_conditions": analyzer.conditions,
            "total_function_calls": analyzer.function_calls,
            "maximum_if_nesting": analyzer.max_nesting,
            "functions": analyzer.functions,
            "classes": analyzer.classes,
            "imports": analyzer.imports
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
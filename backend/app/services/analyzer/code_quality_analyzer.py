import ast
from collections import defaultdict


def analyze_code_quality(code: str) -> dict:
    """
    Analyze Python code complexity, maintainability,
    duplicate blocks, and estimated technical debt.
    """

    if not isinstance(code, str) or not code.strip():
        return {
            "status": "invalid",
            "message": "Please provide Python code.",
            "functions": [],
            "duplicate_blocks": [],
            "summary": {}
        }

    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return {
            "status": "invalid",
            "message": f"Syntax error: {error.msg}",
            "line": error.lineno,
            "functions": [],
            "duplicate_blocks": [],
            "summary": {}
        }

    functions = []
    duplicate_groups = defaultdict(list)
    total_complexity = 0
    total_lines = len(code.splitlines())

    class FunctionAnalyzer(ast.NodeVisitor):
        def __init__(self):
            self.complexity = 1
            self.decisions = 0

        def visit_FunctionDef(self, node):
            return

        def visit_AsyncFunctionDef(self, node):
            return

        def visit_ClassDef(self, node):
            return

        def visit_ListComp(self, node):
            self._visit_comprehension(node)

        def visit_SetComp(self, node):
            self._visit_comprehension(node)

        def visit_DictComp(self, node):
            self._visit_comprehension(node)

        def visit_GeneratorExp(self, node):
            self._visit_comprehension(node)

        def _visit_comprehension(self, node):
            decisions = sum(
                1 + len(generator.ifs)
                for generator in node.generators
            )
            self.complexity += decisions
            self.decisions += decisions
            self.generic_visit(node)

        def visit_If(self, node):
            self.complexity += 1
            self.decisions += 1
            self.generic_visit(node)

        def visit_For(self, node):
            self.complexity += 1
            self.decisions += 1
            self.generic_visit(node)

        def visit_AsyncFor(self, node):
            self.complexity += 1
            self.decisions += 1
            self.generic_visit(node)

        def visit_While(self, node):
            self.complexity += 1
            self.decisions += 1
            self.generic_visit(node)

        def visit_Try(self, node):
            self.complexity += len(node.handlers)
            self.decisions += len(node.handlers)
            self.generic_visit(node)

        def visit_BoolOp(self, node):
            extra = max(0, len(node.values) - 1)
            self.complexity += extra
            self.decisions += extra
            self.generic_visit(node)

        def visit_IfExp(self, node):
            self.complexity += 1
            self.decisions += 1
            self.generic_visit(node)

        def visit_Match(self, node):
            cases = len(node.cases)
            self.complexity += cases
            self.decisions += cases
            self.generic_visit(node)

    # Analyze each function independently.
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            analyzer = FunctionAnalyzer()

            for statement in node.body:
                analyzer.visit(statement)

            complexity = analyzer.complexity
            total_complexity += complexity

            if complexity <= 5:
                rating = "low"
            elif complexity <= 10:
                rating = "moderate"
            else:
                rating = "high"

            function_body = ast.Module(
                body=node.body,
                type_ignores=[]
            )

            function_source = ast.dump(
                function_body,
                annotate_fields=False,
                include_attributes=False
            )

            functions.append({
                "name": node.name,
                "line": node.lineno,
                "complexity": complexity,
                "decision_points": analyzer.decisions,
                "rating": rating
            })

            duplicate_groups[function_source].append(node.name)

    # Detect repeated functions with identical AST structures.
    duplicate_blocks = []

    for names in duplicate_groups.values():
        if len(names) > 1:
            duplicate_blocks.append({
                "functions": names,
                "occurrences": len(names),
                "message": "Identical function implementations detected."
            })

    # Estimate maintainability using a transparent heuristic.
    average_complexity = (
        total_complexity / len(functions)
        if functions else 1
    )

    complexity_penalty = min(50, max(0, average_complexity - 1) * 5)
    size_penalty = min(20, total_lines / 25)
    duplication_penalty = min(20, len(duplicate_blocks) * 10)

    maintainability_score = max(
        0,
        min(
            100,
            round(
                100
                - complexity_penalty
                - size_penalty
                - duplication_penalty
            )
        )
    )

    # Estimate remediation effort using simple heuristic weights.
    high_complexity_count = sum(
        function["rating"] == "high"
        for function in functions
    )

    moderate_complexity_count = sum(
        function["rating"] == "moderate"
        for function in functions
    )

    technical_debt_minutes = (
        high_complexity_count * 30
        + moderate_complexity_count * 15
        + len(duplicate_blocks) * 20
    )

    if maintainability_score >= 80:
        maintainability_rating = "good"
    elif maintainability_score >= 60:
        maintainability_rating = "fair"
    else:
        maintainability_rating = "poor"

    return {
        "status": "analyzed",
        "functions": functions,
        "duplicate_blocks": duplicate_blocks,
        "summary": {
            "function_count": len(functions),
            "average_complexity": round(average_complexity, 2),
            "maintainability_score": maintainability_score,
            "maintainability_rating": maintainability_rating,
            "technical_debt_minutes": technical_debt_minutes,
            "lines_of_code": total_lines
        }
    }

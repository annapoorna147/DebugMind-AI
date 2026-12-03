FIX_RULES = {
    "DIV001": {
        "title": "Prevent division by zero",
        "recommendation": "Validate the denominator before performing division.",
        "example": "if denominator != 0:\n    result = numerator / denominator",
        "auto_fixable": False
    },
    "SEC001": {
        "title": "Replace unsafe eval()",
        "recommendation": "Avoid eval(). Use ast.literal_eval() for safely parsing Python literals when appropriate.",
        "example": "import ast\nvalue = ast.literal_eval(user_input)",
        "auto_fixable": False
    },
    "SEC002": {
        "title": "Avoid unsafe exec()",
        "recommendation": "Replace exec() with explicit functions or controlled operations.",
        "example": "def perform_action():\n    return 'Action completed'",
        "auto_fixable": False
    },
    "BUG001": {
        "title": "Fix mutable default arguments",
        "recommendation": "Use None as the default and create a new collection inside the function.",
        "example": "def process(items=None):\n    if items is None:\n        items = []",
        "auto_fixable": False
    },
    "BUG002": {
        "title": "Avoid bare except clauses",
        "recommendation": "Catch specific exception types instead of catching every exception.",
        "example": "try:\n    operation()\nexcept ValueError as error:\n    print(error)",
        "auto_fixable": False
    },
    "BUG003": {
        "title": "Handle silently ignored exceptions",
        "recommendation": "Log the exception or handle it explicitly instead of silently ignoring it.",
        "example": "try:\n    operation()\nexcept ValueError as error:\n    print(f'Operation failed: {error}')",
        "auto_fixable": False
    },
    "BUG004": {
        "title": "Correct identity comparisons",
        "recommendation": "Use == or != for comparing values. Reserve is and is not for object identity checks, especially None.",
        "example": "if value == 100:\n    print('Value matched')",
        "auto_fixable": False
    },
    "BUG005": {
        "title": "Improve floating-point comparisons",
        "recommendation": "Avoid exact equality comparisons with floating-point values. Use math.isclose() with an appropriate tolerance.",
        "example": "import math\n\nif math.isclose(result, 0.1, rel_tol=1e-9):\n    print('Values are approximately equal')",
        "auto_fixable": False
    }
}


def recommend_fixes(findings: list) -> dict:
    """
    Generate targeted fix recommendations from debugging findings.
    Does not modify or execute submitted code.
    """

    recommendations = []

    for index, finding in enumerate(findings):
        code = finding.get("code")
        rule = FIX_RULES.get(code)

        if rule:
            recommendations.append({
                "finding_index": index,
                "code": code,
                "line": finding.get("line"),
                "severity": finding.get("severity", "warning"),
                "title": rule["title"],
                "recommendation": rule["recommendation"],
                "example": rule["example"],
                "auto_fixable": rule["auto_fixable"]
            })

        elif finding.get("suggestion"):
            recommendations.append({
                "finding_index": index,
                "code": code,
                "line": finding.get("line"),
                "severity": finding.get("severity", "warning"),
                "title": "Recommended fix",
                "recommendation": finding["suggestion"],
                "example": None,
                "auto_fixable": False
            })

    return {
        "status": "completed",
        "total_recommendations": len(recommendations),
        "recommendations": recommendations
    }

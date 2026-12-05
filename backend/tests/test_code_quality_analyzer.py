from app.services.analyzer.code_quality_analyzer import analyze_code_quality


def test_analyzes_simple_function():
    result = analyze_code_quality(
        "def greet():\n    return 'Hello'\n"
    )

    assert result["status"] == "analyzed"
    assert result["summary"]["function_count"] == 1
    assert result["functions"][0]["complexity"] == 1


def test_detects_high_complexity_function():
    code = """
def complex_function(value):
    if value > 0:
        if value > 10:
            if value > 20:
                return "high"
    return "low"
"""

    result = analyze_code_quality(code)

    assert result["functions"][0]["complexity"] == 4


def test_detects_duplicate_functions():
    code = """
def first():
    return 100

def second():
    return 100
"""

    result = analyze_code_quality(code)

    assert len(result["duplicate_blocks"]) == 1
    assert result["duplicate_blocks"][0]["occurrences"] == 2


def test_calculates_maintainability_score():
    result = analyze_code_quality(
        "def add(a, b):\n    return a + b\n"
    )

    score = result["summary"]["maintainability_score"]

    assert 0 <= score <= 100


def test_returns_technical_debt_estimate():
    code = """
def complex_function(value):
    if value > 0:
        if value > 10:
            if value > 20:
                return "high"
    return "low"
"""

    result = analyze_code_quality(code)

    assert result["summary"]["technical_debt_minutes"] >= 0


def test_handles_empty_code():
    result = analyze_code_quality("")

    assert result["status"] == "invalid"


def test_handles_invalid_python():
    result = analyze_code_quality("def broken(")

    assert result["status"] == "invalid"
    assert result["line"] == 1


def test_handles_code_without_functions():
    result = analyze_code_quality("x = 10\n")

    assert result["status"] == "analyzed"
    assert result["summary"]["function_count"] == 0
    assert result["summary"]["maintainability_score"] >= 0


def test_nested_function_complexity_is_analyzed_independently():
    code = """
def outer():
    def inner():
        if True:
            return 1
    return inner()
"""

    result = analyze_code_quality(code)

    functions = {item["name"]: item for item in result["functions"]}

    assert functions["outer"]["complexity"] == 1
    assert functions["inner"]["complexity"] == 2


def test_list_comprehension_increases_complexity():
    code = """
def collect(values):
    return [value for value in values if value > 0]
"""

    result = analyze_code_quality(code)

    function = result["functions"][0]

    assert function["complexity"] == 3
    assert function["decision_points"] == 2

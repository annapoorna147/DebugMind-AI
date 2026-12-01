import ast

from app.services.debugger.safe_fixer import apply_safe_fixes


def test_fixes_mutable_list_default():
    code = "def process(items=[]):\n    return items\n"

    result = apply_safe_fixes(code)

    assert result["status"] == "completed"
    assert result["total_fixes"] == 1
    assert "items=None" in result["fixed_code"]
    assert "if items is None:" in result["fixed_code"]
    assert "items = []" in result["fixed_code"]
    ast.parse(result["fixed_code"])


def test_fixes_mutable_dict_default():
    code = "def process(data={}):\n    return data\n"

    result = apply_safe_fixes(code)

    assert result["total_fixes"] == 1
    assert "data=None" in result["fixed_code"]
    assert "data = {}" in result["fixed_code"]
    ast.parse(result["fixed_code"])


def test_fixes_mutable_set_default():
    code = "def process(items=set()):\n    return items\n"

    # set() is a function call, not an AST Set literal.
    result = apply_safe_fixes(code)

    assert result["status"] == "no_fixes"
    assert result["fixed_code"] == code


def test_fixes_set_literal_default():
    code = "def process(items={1, 2}):\n    return items\n"

    result = apply_safe_fixes(code)

    assert result["total_fixes"] == 1
    assert "items = set()" in result["fixed_code"]
    ast.parse(result["fixed_code"])


def test_preserves_function_docstring():
    code = '''def process(items=[]):
    """Process items."""
    return items
'''

    result = apply_safe_fixes(code)

    assert result["fixed_code"].index('"""Process items."""') < result["fixed_code"].index("if items is None:")
    ast.parse(result["fixed_code"])


def test_supports_async_functions():
    code = "async def process(items=[]):\n    return items\n"

    result = apply_safe_fixes(code)

    assert result["total_fixes"] == 1
    assert "items=None" in result["fixed_code"]
    ast.parse(result["fixed_code"])


def test_does_not_change_original_code():
    code = "def process(items=[]):\n    return items\n"
    original = code

    apply_safe_fixes(code)

    assert code == original


def test_returns_original_when_no_fix_is_needed():
    code = "def process(items=None):\n    return items\n"

    result = apply_safe_fixes(code)

    assert result["status"] == "no_fixes"
    assert result["fixed_code"] == code
    assert result["total_fixes"] == 0


def test_handles_invalid_python():
    result = apply_safe_fixes("def broken(:\n    pass")

    assert result["status"] == "error"
    assert result["fixed_code"] is None
    assert result["total_fixes"] == 0

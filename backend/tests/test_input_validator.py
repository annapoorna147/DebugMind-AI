from app.services.validator.input_validator import (
    validate_code,
    validate_traceback,
)


def test_accepts_valid_python():
    assert validate_code("print('Hello')")["valid"] is True


def test_rejects_empty_code():
    assert validate_code("")["valid"] is False


def test_rejects_whitespace_code():
    assert validate_code("   ")["valid"] is False


def test_rejects_oversized_code():
    assert validate_code("x" * 50001)["valid"] is False


def test_detects_invalid_python_syntax():
    result = validate_code("def broken(:")
    assert result["valid"] is False
    assert result["error"] == "Invalid Python syntax."


def test_accepts_missing_traceback():
    assert validate_traceback(None)["valid"] is True


def test_accepts_valid_traceback():
    assert validate_traceback("ValueError: invalid value")["valid"] is True


def test_rejects_empty_traceback():
    assert validate_traceback("   ")["valid"] is False


def test_rejects_oversized_traceback():
    assert validate_traceback("x" * 20001)["valid"] is False

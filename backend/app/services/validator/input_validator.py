import ast


MAX_CODE_LENGTH = 50_000
MAX_TRACEBACK_LENGTH = 20_000


def validate_code(code: str) -> dict:
    if not isinstance(code, str):
        return {
            "valid": False,
            "error": "Code must be a string."
        }

    if not code.strip():
        return {
            "valid": False,
            "error": "Code cannot be empty."
        }

    if len(code) > MAX_CODE_LENGTH:
        return {
            "valid": False,
            "error": "Code exceeds the maximum allowed length."
        }

    try:
        ast.parse(code)
    except SyntaxError as error:
        return {
            "valid": False,
            "error": "Invalid Python syntax.",
            "line": error.lineno,
            "column": error.offset
        }

    return {
        "valid": True,
        "error": None
    }


def validate_traceback(traceback: str | None) -> dict:
    if traceback is None:
        return {
            "valid": True,
            "error": None
        }

    if not isinstance(traceback, str):
        return {
            "valid": False,
            "error": "Traceback must be a string."
        }

    if not traceback.strip():
        return {
            "valid": False,
            "error": "Traceback cannot be empty."
        }

    if len(traceback) > MAX_TRACEBACK_LENGTH:
        return {
            "valid": False,
            "error": "Traceback exceeds the maximum allowed length."
        }

    return {
        "valid": True,
        "error": None
    }

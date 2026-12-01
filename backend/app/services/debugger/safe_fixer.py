import ast


def _line_start(source_lines, line_number):
    return sum(len(line) for line in source_lines[:line_number - 1])


def _byte_column_to_char(line, byte_column):
    return len(line.encode("utf-8")[:byte_column].decode("utf-8"))


def apply_safe_fixes(code: str) -> dict:
    """
    Safely fix supported mutable default arguments (BUG001).

    The original source is never executed or modified in place.
    """

    try:
        tree = ast.parse(code)
    except (SyntaxError, ValueError, TypeError) as error:
        return {
            "status": "error",
            "message": f"Invalid Python code: {error}",
            "fixed_code": None,
            "total_fixes": 0
        }

    lines = code.splitlines(keepends=True)
    edits = []
    fixes = []

    class MutableDefaultVisitor(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            self.process_function(node)
            self.generic_visit(node)

        def visit_AsyncFunctionDef(self, node):
            self.process_function(node)
            self.generic_visit(node)

        def process_function(self, node):
            positional_args = node.args.posonlyargs + node.args.args
            defaults = node.args.defaults

            first_default_index = len(positional_args) - len(defaults)

            mutable_defaults = []

            for index, default in enumerate(defaults):
                if isinstance(default, (ast.List, ast.Dict, ast.Set)):
                    argument = positional_args[first_default_index + index]

                    if not isinstance(argument, ast.arg):
                        continue

                    mutable_defaults.append((argument.arg, default))

            if not mutable_defaults:
                return

            # Replace mutable default expressions with None.
            for argument_name, default in mutable_defaults:
                start_line = lines[default.lineno - 1]
                end_line = lines[default.end_lineno - 1]

                start = (
                    _line_start(lines, default.lineno)
                    + _byte_column_to_char(start_line, default.col_offset)
                )

                end = (
                    _line_start(lines, default.end_lineno)
                    + _byte_column_to_char(end_line, default.end_col_offset)
                )

                edits.append((start, end, "None"))

                fixes.append({
                    "function": node.name,
                    "argument": argument_name,
                    "line": default.lineno
                })

            # Preserve a function docstring before inserting initialization.
            first_statement = node.body[0]

            if (
                isinstance(first_statement, ast.Expr)
                and isinstance(first_statement.value, ast.Constant)
                and isinstance(getattr(first_statement.value, "value", None), str)
            ):
                if len(node.body) > 1:
                    insertion_line = node.body[1].lineno
                else:
                    insertion_line = first_statement.end_lineno + 1
            else:
                insertion_line = first_statement.lineno

            if insertion_line > len(lines):
                insertion_position = len(code)
                indentation = " " * (node.col_offset + 4)
            else:
                insertion_position = _line_start(lines, insertion_line)
                statement_line = lines[insertion_line - 1]
                indentation = " " * (
                    _byte_column_to_char(
                        statement_line,
                        node.body[1].col_offset
                        if (
                            isinstance(first_statement, ast.Expr)
                            and isinstance(first_statement.value, ast.Constant)
                            and isinstance(getattr(first_statement.value, "value", None), str)
                            and len(node.body) > 1
                        )
                        else first_statement.col_offset
                    )
                )

            initialization = "".join(
                f"{indentation}if {name} is None:\n"
                f"{indentation}    {name} = {default_type}\n"
                for name, default in mutable_defaults
                for default_type in [
                    "[]" if isinstance(default, ast.List)
                    else "{}" if isinstance(default, ast.Dict)
                    else "set()"
                ]
            )

            edits.append((
                insertion_position,
                insertion_position,
                initialization
            ))

    MutableDefaultVisitor().visit(tree)

    if not fixes:
        return {
            "status": "no_fixes",
            "message": "No supported safe fixes were found.",
            "fixed_code": code,
            "total_fixes": 0
        }

    fixed_code = code

    # Apply edits from the end to preserve source positions.
    for start, end, replacement in sorted(
        edits,
        key=lambda edit: (edit[0], edit[1]),
        reverse=True
    ):
        fixed_code = fixed_code[:start] + replacement + fixed_code[end:]

    return {
        "status": "completed",
        "message": "Safe fixes applied successfully.",
        "fixed_code": fixed_code,
        "total_fixes": len(fixes),
        "fixes": fixes
    }

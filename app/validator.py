import ast
import logging

logger = logging.getLogger(__name__)


def validate_python_syntax(python_code: str) -> dict:
    """
    Validate that the converted Python code has correct syntax.

    Args:
        python_code: The Python code string to validate

    Returns:
        dict with is_valid, errors, and warnings
    """
    errors = []
    warnings = []

    if not python_code.strip():
        return {
            "is_valid": False,
            "errors": ["Code is empty"],
            "warnings": []
        }

    try:
        ast.parse(python_code)
        logger.info("Syntax validation passed")
    except SyntaxError as e:
        errors.append(f"Syntax error on line {e.lineno}: {e.msg}")
        logger.error(f"Syntax validation failed: {e}")

    lines = python_code.split("\n")
    for i, line in enumerate(lines, 1):
        if len(line) > 120:
            warnings.append(f"Line {i} exceeds 120 characters")

    has_functions = "def " in python_code
    has_docstrings = '"""' in python_code or "'''" in python_code
    if has_functions and not has_docstrings:
        warnings.append("Functions found without docstrings")

    if "DBMS_OUTPUT" in python_code.upper():
        warnings.append("PL/SQL DBMS_OUTPUT found — should be replaced with logging")

    if ":NEW" in python_code or ":OLD" in python_code:
        warnings.append("PL/SQL :NEW or :OLD references found — check conversion")

    return {
        "is_valid": len(errors) == 0,
        "errors": errors,
        "warnings": warnings
    }


def calculate_complexity_score(plsql_code: str) -> dict:
    """
    Calculate a complexity score for the PL/SQL input.

    Args:
        plsql_code: The original PL/SQL code

    Returns:
        dict with score, level, and breakdown
    """
    code_upper = plsql_code.upper()
    score = 0
    breakdown = []

    cursors = code_upper.count("CURSOR")
    if cursors > 0:
        score += cursors * 2
        breakdown.append(f"{cursors} cursor(s) found (+{cursors * 2})")

    exceptions = code_upper.count("EXCEPTION")
    if exceptions > 0:
        score += exceptions * 1
        breakdown.append(f"{exceptions} exception block(s) (+{exceptions})")

    loops = code_upper.count("LOOP")
    if loops > 0:
        score += loops * 2
        breakdown.append(f"{loops} loop(s) (+{loops * 2})")

    conditionals = code_upper.count("IF ") + code_upper.count("CASE ")
    if conditionals > 0:
        score += conditionals * 1
        breakdown.append(f"{conditionals} conditional(s) (+{conditionals})")

    lines = len(plsql_code.split("\n"))
    line_score = lines // 10
    score += line_score
    breakdown.append(f"{lines} lines of code (+{line_score})")

    if score <= 5:
        level = "Simple"
    elif score <= 15:
        level = "Moderate"
    elif score <= 30:
        level = "Complex"
    else:
        level = "Very Complex"

    return {
        "score": score,
        "level": level,
        "breakdown": breakdown
    }
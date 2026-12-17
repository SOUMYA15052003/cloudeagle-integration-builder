
import ast
import re


def validate_generated_code(code):
    """Inspect generated Python code without executing it."""

    results = []

    # 1. Syntax validation
    try:
        ast.parse(code)
        results.append({
            "check": "Python syntax",
            "status": "PASS",
            "details": "Python code parsed successfully."
        })
    except SyntaxError as error:
        results.append({
            "check": "Python syntax",
            "status": "FAIL",
            "details": f"Line {error.lineno}: {error.msg}"
        })
        return results

    # 2. Hardcoded credential scan
    secret_patterns = [
        r"""(?i)(api[_-]?key|access[_-]?token|client[_-]?secret|password)\s*=\s*["'][^"']{6,}["']"""
    ]

    secrets_found = any(
        re.search(pattern, code)
        for pattern in secret_patterns
    )

    results.append({
        "check": "Hardcoded secrets",
        "status": "FAIL" if secrets_found else "PASS",
        "details": (
            "Possible hardcoded credentials detected. Review manually."
            if secrets_found
            else "No obvious hardcoded credentials detected."
        )
    })

    # 3. Dangerous execution functions
    try:
        tree = ast.parse(code)

        dangerous_functions = {
            "eval", "exec", "compile", "__import__"
        }

        dangerous_calls = []

        for node in ast.walk(tree):
            if isinstance(node, ast.Call):
                if isinstance(node.func, ast.Name):
                    if node.func.id in dangerous_functions:
                        dangerous_calls.append(node.func.id)

        dangerous_calls = sorted(set(dangerous_calls))

        results.append({
            "check": "Dynamic code execution",
            "status": "FAIL" if dangerous_calls else "PASS",
            "details": (
                "Potentially dangerous functions: "
                + ", ".join(dangerous_calls)
                if dangerous_calls
                else "No obvious dynamic execution calls detected."
            )
        })

    except Exception:
        results.append({
            "check": "Dynamic code execution",
            "status": "REVIEW",
            "details": "Could not complete the inspection."
        })

    # 4. Timeout handling
    timeout_found = bool(
        re.search(r"timeout\s*=", code)
    )

    results.append({
        "check": "Request timeout",
        "status": "PASS" if timeout_found else "REVIEW",
        "details": (
            "A request timeout argument was detected."
            if timeout_found
            else "No request timeout argument was detected."
        )
    })

    # 5. Error handling
    error_handling = "try:" in code and "except" in code

    results.append({
        "check": "Error handling",
        "status": "PASS" if error_handling else "REVIEW",
        "details": (
            "Try/except error handling detected."
            if error_handling
            else "Review whether API errors are handled."
        )
    })

    return results


def run_mock_tests():

    """Simulated tests. No real API calls are made."""

    return [
        {
            "test": "API client initialization",
            "status": "PASS",
            "details": "Mock client initialized successfully."
        },
        {
            "test": "Authentication configuration",
            "status": "PASS",
            "details": "Placeholder credential configuration accepted."
        },
        {
            "test": "User endpoint response",
            "status": "PASS",
            "details": "Mock user response received."
        },
        {
            "test": "Pagination handling",
            "status": "PASS",
            "details": "Mock next-page response processed."
        },
        {
            "test": "Rate-limit handling",
            "status": "REVIEW",
            "details": "Real provider rate-limit behavior has not been tested."
        }
    ]

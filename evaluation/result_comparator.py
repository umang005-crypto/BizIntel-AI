from collections import Counter
from decimal import Decimal
from datetime import date, datetime
import math


def normalize_value(value):
    """Normalize database values for deterministic comparison."""

    if value is None:
        return ("null", None)

    if isinstance(value, bool):
        return ("bool", value)

    if isinstance(value, (int, float, Decimal)):

        number = Decimal(str(value))

        if not number.is_finite():
            raise ValueError("Non-finite numeric result.")

        return ("number", number.normalize())

    if isinstance(value, (datetime, date)):
        return ("date", value.isoformat())

    if isinstance(value, str):
        return ("text", value)

    raise TypeError(
        f"Unsupported result type: {type(value).__name__}"
    )


def normalize_rows(rows):

    return [
        tuple(normalize_value(value) for value in row)
        for row in rows
    ]


def compare_results(
    expected_columns,
    expected_rows,
    actual_columns,
    actual_rows,
    order_sensitive=False,
):
    """Compare result values while ignoring column aliases."""

    if len(expected_columns) != len(actual_columns):

        return {
            "correct": False,
            "reason": "column_count_mismatch",
            "expected": len(expected_columns),
            "actual": len(actual_columns),
        }

    if len(expected_rows) != len(actual_rows):

        return {
            "correct": False,
            "reason": "row_count_mismatch",
            "expected": len(expected_rows),
            "actual": len(actual_rows),
        }

    expected = normalize_rows(expected_rows)
    actual = normalize_rows(actual_rows)

    if order_sensitive:

        correct = expected == actual

    else:

        # Counter preserves duplicate row frequencies.
        correct = Counter(expected) == Counter(actual)

    return {
        "correct": correct,
        "reason": (
            "exact_result_match"
            if correct
            else "result_value_mismatch"
        ),
        "expected_rows": len(expected_rows),
        "actual_rows": len(actual_rows),
    }

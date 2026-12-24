from decimal import Decimal

from evaluation.result_comparator import compare_results


def check(name, expected, actual, correct,
          order_sensitive=False,
          expected_columns=None,
          actual_columns=None):

    result = compare_results(
        expected_columns or ["value"],
        expected,
        actual_columns or ["value"],
        actual,
        order_sensitive=order_sensitive,
    )

    assert result["correct"] == correct, (
        f"{name}: {result}"
    )

    print(f"PASS: {name}")


check(
    "Identical numeric values",
    [[1000]],
    [[1000]],
    True,
)

check(
    "Integer and decimal equivalence",
    [[5]],
    [[Decimal("5.00")]],
    True,
)

check(
    "Different column aliases",
    [[1000]],
    [[1000]],
    True,
    expected_columns=["total_orders"],
    actual_columns=["order_count"],
)

check(
    "Unordered row equivalence",
    [[1], [2], [3]],
    [[3], [1], [2]],
    True,
)

check(
    "Ordered row mismatch",
    [[1], [2], [3]],
    [[3], [1], [2]],
    False,
    order_sensitive=True,
)

check(
    "Incorrect numeric result",
    [[805]],
    [[695]],
    False,
)

check(
    "Missing rows",
    [[1], [2]],
    [[1]],
    False,
)

check(
    "Duplicate row mismatch",
    [[1], [1], [2]],
    [[1], [2], [2]],
    False,
)

check(
    "NULL equivalence",
    [[None]],
    [[None]],
    True,
)

check(
    "NULL versus zero",
    [[None]],
    [[0]],
    False,
)

check(
    "Empty result equivalence",
    [],
    [],
    True,
)

check(
    "Incorrect column count",
    [[1, 2]],
    [[1]],
    False,
    expected_columns=["a", "b"],
    actual_columns=["a"],
)

check(
    "Text comparison",
    [["Hair"]],
    [["Skin"]],
    False,
)

check(
    "Rounded decimal equivalence",
    [[Decimal("447.64")]],
    [[447.64]],
    True,
)

print("\nALL 14 COMPARATOR TESTS PASSED")

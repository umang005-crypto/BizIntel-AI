import json

from agent1.business_analytics import analyze_results


columns = ["category", "revenue"]

rows = [
    ["Hair", 101637],
    ["Makeup", 81085],
    ["Body", 76011],
    ["Skin", 52378],
]

summary = analyze_results(
    columns,
    rows,
    additive_metrics=["revenue"]
)

print(json.dumps(summary, indent=4))

metric = summary["metrics"][0]

assert summary["row_count"] == 4
assert metric["total"] == "311111"
assert metric["maximum"] == "101637"
assert metric["minimum"] == "52378"
assert metric["mean_of_returned_values"] == "77777.75"
assert metric["largest_value_share_pct"] == "32.67"

print("\nPASS: Revenue analytics verified")


# Ensure averages are not incorrectly summed.

summary = analyze_results(
    ["country", "average_order_value"],
    [
        ["India", 200],
        ["USA", 400],
    ]
)

assert "total" not in summary["metrics"][0]

print("PASS: Non-additive metric protected")


# Empty result handling.

summary = analyze_results(["revenue"], [])

assert summary["row_count"] == 0
assert summary["metrics"] == []

print("PASS: Empty result handled")


# Null handling.

summary = analyze_results(
    ["revenue"],
    [[100], [None], [200]],
    additive_metrics=["revenue"]
)

assert summary["metrics"][0]["total"] == "300"
assert summary["metrics"][0]["missing_count"] == 1

print("PASS: Missing values handled")

print("\nALL 4 ANALYTICS TESTS PASSED")
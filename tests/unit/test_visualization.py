from agent1.visualization import create_visualization


# Test 1: Category comparison.
fig = create_visualization(
    ["category", "revenue"],
    [
        ["Hair", 101637],
        ["Makeup", 81085],
        ["Body", 76011],
        ["Skin", 52378],
    ],
)

assert fig.data[0].type == "bar"

fig.write_html("test_revenue_chart.html")

print("PASS: Bar chart generated")


# Test 2: KPI indicator.
fig = create_visualization(
    ["total_orders"],
    [[1000]],
)

assert fig.data[0].type == "indicator"

print("PASS: KPI indicator generated")


# Test 3: Time series.
fig = create_visualization(
    ["month", "revenue"],
    [
        ["2024-01-01", 25000],
        ["2024-02-01", 28000],
        ["2024-03-01", 31000],
    ],
)

assert fig.data[0].type == "scatter"
assert "lines" in fig.data[0].mode

print("PASS: Time-series line chart generated")


# Test 4: Numeric relationship.
fig = create_visualization(
    ["quantity", "revenue"],
    [
        [10, 500],
        [20, 1000],
        [30, 1500],
    ],
)

assert fig.data[0].type == "scatter"
assert fig.data[0].mode == "markers"

print("PASS: Scatter plot generated")


# Test 5: Empty results.
assert create_visualization(["revenue"], []) is None

print("PASS: Empty result handled")

print("\nALL 5 VISUALIZATION TESTS PASSED")
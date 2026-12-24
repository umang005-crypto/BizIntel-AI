
from uuid import uuid4

from agent1.history_store import (
    create_history_table,
    save_analysis,
    get_analysis_history,
    clear_user_history,
)

username = f"test_{uuid4().hex}"

response = {
    "question": "How many orders do we have?",
    "sql": "SELECT COUNT(*) FROM orders;",
    "columns": ["total_orders"],
    "result": [(1000,)],
    "insight": "The business has 1000 orders.",
    "chart_path": "",
    "report_path": "",
}

# Test 1: Table accessibility
create_history_table()
print("PASS: History table accessible")

try:
    # Test 2: Save analysis
    save_analysis(username, response)
    print("PASS: Analysis saved")

    # Test 3: Retrieve analysis
    history = get_analysis_history(username)

    assert len(history) == 1
    assert history[0]["question"] == response["question"]
    assert history[0]["sql"] == response["sql"]
    assert history[0]["columns"] == ["total_orders"]
    assert history[0]["result"] == [[1000]]

    print("PASS: Analysis retrieved correctly")
    print(history[0])

finally:
    # Remove only this test user's history
    clear_user_history(username)

# Test 4: Verify deletion
assert get_analysis_history(username) == []

print("PASS: Test history cleared")
print("\nALL HISTORY STORE TESTS PASSED")

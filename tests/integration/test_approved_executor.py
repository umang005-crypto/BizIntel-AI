from uuid import uuid4
from unittest.mock import patch

from agent1.approval_store import (
    create_approval,
    approve_query,
    reject_query,
    get_approval,
)

from agent1.approved_executor import (
    execute_approved_query,
)

username = f"test_{uuid4().hex[:8]}"

proposal = {
    "status": "pending_approval",
    "question": "Show total number of orders",
    "sql": "SELECT COUNT(*) AS total_orders FROM orders;",
    "rag_used": True,
    "rag_sources": ["schema_context.md"],
}


def expect_blocked(action, message):
    try:
        action()
    except (ValueError, LookupError):
        print(f"PASS: {message}")
    else:
        raise AssertionError(message)


# Test 1: Pending query cannot execute.
approval = create_approval(username, proposal)
approval_id = approval["approval_id"]

with patch(
    "agent1.approved_executor.execute_sql"
) as executor:

    expect_blocked(
        lambda: execute_approved_query(
            approval_id, username, 1
        ),
        "Pending SQL execution blocked",
    )

    executor.assert_not_called()


# Test 2: Approve and execute actual SQL.
approve_query(approval_id, username, 1)

response = execute_approved_query(
    approval_id,
    username,
    1,
)

assert response["status"] == "executed"
assert response["executed"] is True
assert response["human_approved"] is True
assert response["sql"] == proposal["sql"]
assert response["columns"] == ["total_orders"]
assert response["result"][0][0] == 1000

print("PASS: Approved SQL executed successfully")
print("Columns:", response["columns"])
print("Result:", response["result"])


# Test 3: Verify persistent execution status.
saved = get_approval(approval_id, username)

assert saved["status"] == "executed"

print("PASS: Execution status persisted")


# Test 4: Block duplicate execution.
with patch(
    "agent1.approved_executor.execute_sql"
) as executor:

    expect_blocked(
        lambda: execute_approved_query(
            approval_id, username, 1
        ),
        "Duplicate execution blocked",
    )

    executor.assert_not_called()


# Test 5: Block rejected SQL.
rejected = create_approval(username, proposal)
rejected_id = rejected["approval_id"]

reject_query(rejected_id, username, 1)

with patch(
    "agent1.approved_executor.execute_sql"
) as executor:

    expect_blocked(
        lambda: execute_approved_query(
            rejected_id, username, 1
        ),
        "Rejected SQL execution blocked",
    )

    executor.assert_not_called()


# Test 6: Block unauthorized execution.
other = create_approval(username, proposal)
other_id = other["approval_id"]

approve_query(other_id, username, 1)

with patch(
    "agent1.approved_executor.execute_sql"
) as executor:

    expect_blocked(
        lambda: execute_approved_query(
            other_id, "another_analyst", 1
        ),
        "Unauthorized execution blocked",
    )

    executor.assert_not_called()


# Test 7: Handle database execution failure.
failed = create_approval(username, proposal)
failed_id = failed["approval_id"]

approve_query(failed_id, username, 1)

with patch(
    "agent1.approved_executor.execute_sql",
    side_effect=RuntimeError("Simulated DB failure"),
) as executor:

    response = execute_approved_query(
        failed_id, username, 1
    )

    executor.assert_called_once_with(
        proposal["sql"],
        allowed_tables=[
            "customers",
            "products",
            "orders",
            "order_items",
        ],
    )

assert response["status"] == "failed"

saved = get_approval(failed_id, username)

assert saved["status"] == "failed"

print("PASS: Failure recorded without automatic retry")

print("\nAll 7 approved executor tests passed.")
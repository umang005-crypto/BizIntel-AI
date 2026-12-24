from uuid import uuid4

from agent1.approval_store import (
    create_approval,
    get_approval,
    edit_approval,
    approve_query,
    reject_query,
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


# Test 1: Create a proposal
approval = create_approval(username, proposal)
approval_id = approval["approval_id"]

assert approval["revision"] == 1
assert approval["status"] == "pending"

print("PASS: Initial proposal created")


# Test 2: Edit SQL
edited_sql = """
SELECT COUNT(*) AS total_orders
FROM orders
WHERE status = 'Completed';
""".strip()

edited = edit_approval(
    approval_id,
    username,
    1,
    edited_sql,
    "Count completed orders only.",
)

assert edited["revision"] == 2
assert edited["status"] == "pending"
assert edited["proposed_sql"] == edited_sql
assert edited["original_sql"] == proposal["sql"]
assert edited["approved_sql"] is None

print("PASS: SQL edited and revision incremented")


# Test 3: Block outdated approval
expect_blocked(
    lambda: approve_query(approval_id, username, 1),
    "Outdated revision blocked",
)


# Test 4: Block another analyst
expect_blocked(
    lambda: approve_query(approval_id, "another_analyst", 2),
    "Unauthorized approval blocked",
)


# Test 5: Block unsafe edits
expect_blocked(
    lambda: edit_approval(
        approval_id,
        username,
        2,
        "DROP TABLE orders;",
    ),
    "Unsafe SQL edit blocked",
)


# Test 6: Approve the correct revision
approved = approve_query(
    approval_id,
    username,
    2,
)

assert approved["status"] == "approved"
assert approved["approved_sql"] == edited_sql

print("PASS: Exact SQL revision approved")


# Test 7: Block repeated approval
expect_blocked(
    lambda: approve_query(approval_id, username, 2),
    "Duplicate approval blocked",
)


# Test 8: Block editing after approval
expect_blocked(
    lambda: edit_approval(
        approval_id,
        username,
        2,
        proposal["sql"],
    ),
    "Editing approved SQL blocked",
)


# Test 9: Reject a separate proposal
second = create_approval(username, proposal)

rejected = reject_query(
    second["approval_id"],
    username,
    1,
    "Incorrect business requirement.",
)

assert rejected["status"] == "rejected"
assert rejected["approved_sql"] is None

print("PASS: Proposal rejected")


# Test 10: Block approval after rejection
expect_blocked(
    lambda: approve_query(
        second["approval_id"],
        username,
        1,
    ),
    "Rejected proposal cannot be approved",
)

print("\nAll 10 approval lifecycle tests passed.")
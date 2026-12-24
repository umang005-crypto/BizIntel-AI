from uuid import uuid4

from agent1.approval_store import (
    create_approval,
    get_approval,
)

username = f"test_{uuid4().hex[:8]}"

proposal = {
    "status": "pending_approval",
    "question": "Show total number of orders",
    "sql": "SELECT COUNT(*) AS total_orders FROM orders;",
    "rag_used": True,
    "rag_sources": [
        "schema_context.md",
        "business_rules.md",
    ],
}

# Test 1: Create proposal
approval = create_approval(username, proposal)

approval_id = approval["approval_id"]

assert approval["status"] == "pending"
assert approval["revision"] == 1
assert approval["approved_sql"] is None
assert not approval["is_expired"]

print("PASS: Approval created successfully")
print("Approval ID:", approval_id)

# Test 2: Retrieve proposal
saved = get_approval(approval_id, username)

assert saved["proposed_sql"] == proposal["sql"]
assert saved["original_sql"] == proposal["sql"]

print("PASS: Approval retrieved successfully")

# Test 3: Ownership protection
try:
    get_approval(approval_id, "another_analyst")
except LookupError:
    print("PASS: Unauthorized access blocked")
else:
    raise AssertionError("Ownership protection failed")

# Test 4: Reject unsafe SQL
unsafe_proposal = {
    **proposal,
    "sql": "DELETE FROM orders;",
}

try:
    create_approval(username, unsafe_proposal)
except ValueError:
    print("PASS: Unsafe SQL rejected")
else:
    raise AssertionError("Unsafe SQL was accepted")

print("\nAll approval storage tests passed.")
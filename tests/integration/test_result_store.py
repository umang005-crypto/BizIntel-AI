from uuid import uuid4

from agent1.approval_store import (
    create_approval,
    approve_query,
    claim_approved_query,
    get_approval,
)

from agent1.result_store import (
    save_execution_result,
    get_execution_result,
)

from agent1.business_analytics import analyze_results


username = f"test_storage_{uuid4().hex[:8]}"

proposal = {
    "status": "pending_approval",
    "question": "Show total orders",
    "sql": "SELECT COUNT(*) AS total_orders FROM orders;",
    "rag_used": False,
    "rag_sources": [],
}

approval = create_approval(username, proposal)

approval_id = approval["approval_id"]
revision = approval["revision"]

approve_query(approval_id, username, revision)

claim_approved_query(approval_id, username, revision)


# Simulated SQL results for storage testing.

columns = ["total_orders"]
rows = [(1000,)]

analytics = analyze_results(columns, rows)


# Test 1: Persist results.

save_execution_result(
    approval_id,
    username,
    revision,
    columns,
    rows,
    analytics,
)

print("PASS: Analysis result persisted")


# Test 2: Verify execution status.

approval = get_approval(approval_id, username)

assert approval["status"] == "executed"

print("PASS: Execution status updated")


# Test 3: Retrieve results.

stored = get_execution_result(
    approval_id,
    username,
)

assert stored["columns"] == columns
assert stored["result"] == [[1000]]
assert stored["row_count"] == 1
assert stored["analytics_summary"] == analytics

print("PASS: Stored result retrieved accurately")


# Test 4: Prevent unauthorized retrieval.

try:
    get_execution_result(
        approval_id,
        "unauthorized_user",
    )

except LookupError:
    print("PASS: Unauthorized retrieval blocked")

else:
    raise AssertionError("Unauthorized access allowed")


# Test 5: Prevent duplicate storage.

try:
    save_execution_result(
        approval_id,
        username,
        revision,
        columns,
        rows,
        analytics,
    )

except ValueError:
    print("PASS: Duplicate result storage blocked")

else:
    raise AssertionError("Duplicate storage allowed")


print("\nALL 5 RESULT STORAGE TESTS PASSED")
from uuid import uuid4

from agent1.approval_store import (
    create_approval,
    approve_query,
    claim_approved_query,
)

from agent1.result_store import save_execution_result

from agent1.feedback_store import (
    create_verified_feedback,
    list_verified_feedback,
    revoke_feedback,
)

from agent1.business_analytics import analyze_results


username = f"test_feedback_{uuid4().hex[:8]}"
other_user = f"test_other_{uuid4().hex[:8]}"

proposal = {
    "status": "pending_approval",
    "question": "Show total number of orders",
    "sql": "SELECT COUNT(*) AS total_orders FROM orders;",
    "rag_used": False,
    "rag_sources": [],
}

approval = create_approval(username, proposal)

approval_id = approval["approval_id"]
revision = approval["revision"]

explanation = (
    "COUNT(*) correctly counts all records "
    "in the orders table."
)


def expect_error(function, error_type, label):
    try:
        function()
    except error_type:
        print(f"PASS: {label}")
    else:
        raise AssertionError(f"FAIL: {label}")


# TEST 1: Pending approval cannot receive feedback.

expect_error(
    lambda: create_verified_feedback(
        approval_id, username, explanation
    ),
    LookupError,
    "Pending approval feedback blocked",
)


# Prepare a persisted analysis.

approve_query(approval_id, username, revision)

claim_approved_query(
    approval_id, username, revision
)

columns = ["total_orders"]
rows = [(1000,)]

analytics = analyze_results(columns, rows)

save_execution_result(
    approval_id,
    username,
    revision,
    columns,
    rows,
    analytics,
)


# TEST 2: Unauthorized feedback blocked.

expect_error(
    lambda: create_verified_feedback(
        approval_id, other_user, explanation
    ),
    LookupError,
    "Unauthorized feedback blocked",
)


# TEST 3: Empty explanation blocked.

expect_error(
    lambda: create_verified_feedback(
        approval_id, username, " "
    ),
    ValueError,
    "Empty explanation blocked",
)


# TEST 4: Valid feedback stored.

feedback = create_verified_feedback(
    approval_id,
    username,
    explanation,
)

feedback_id = feedback["feedback_id"]

assert feedback["status"] == "verified"
assert feedback["embedding_ready"] is False

print("PASS: Verified feedback stored")


# TEST 5: Duplicate feedback blocked.

expect_error(
    lambda: create_verified_feedback(
        approval_id, username, explanation
    ),
    ValueError,
    "Duplicate feedback blocked",
)


# TEST 6: Feedback retrieved correctly.

records = list_verified_feedback(username)

assert len(records) == 1
assert records[0]["feedback_id"] == feedback_id
assert records[0]["approved_sql"] == proposal["sql"]
assert records[0]["analyst_explanation"] == explanation
assert records[0]["embedding_json"] is None

print("PASS: Verified feedback retrieved accurately")


# TEST 7: User isolation.

assert list_verified_feedback(other_user) == []

print("PASS: Feedback user isolation enforced")


# TEST 8: Unauthorized revocation blocked.

expect_error(
    lambda: revoke_feedback(
        feedback_id, other_user
    ),
    LookupError,
    "Unauthorized revocation blocked",
)


# TEST 9: Owner can revoke feedback.

revoked = revoke_feedback(
    feedback_id, username
)

assert revoked["status"] == "revoked"

print("PASS: Feedback successfully revoked")


# TEST 10: Revoked feedback excluded.

assert list_verified_feedback(username) == []

print("PASS: Revoked feedback excluded from retrieval")


print("\nALL 10 FEEDBACK STORAGE TESTS PASSED")

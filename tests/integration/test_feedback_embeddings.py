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
    save_feedback_embedding,
    revoke_feedback,
)

from rag.feedback_embeddings import (
    generate_feedback_embedding,
    EMBEDDING_MODEL,
)

from agent1.business_analytics import analyze_results


username = f"test_embedding_{uuid4().hex[:8]}"
other_user = f"test_other_{uuid4().hex[:8]}"

question = "Show total number of orders"

proposal = {
    "status": "pending_approval",
    "question": question,
    "sql": "SELECT COUNT(*) AS total_orders FROM orders;",
    "rag_used": False,
    "rag_sources": [],
}


def expect_error(function, error_type, label):
    try:
        function()
    except error_type:
        print(f"PASS: {label}")
    else:
        raise AssertionError(f"FAIL: {label}")


# Prepare an executed and persisted analysis.

approval = create_approval(username, proposal)

approval_id = approval["approval_id"]
revision = approval["revision"]

approve_query(approval_id, username, revision)

claim_approved_query(
    approval_id, username, revision
)

columns = ["total_orders"]
rows = [(1000,)]

save_execution_result(
    approval_id,
    username,
    revision,
    columns,
    rows,
    analyze_results(columns, rows),
)

feedback = create_verified_feedback(
    approval_id,
    username,
    "COUNT(*) correctly counts all orders.",
)

feedback_id = feedback["feedback_id"]


# TEST 1: Generate embedding.

vector = generate_feedback_embedding(question)

assert len(vector) == 3072

print("PASS: Valid 3072-dimensional embedding generated")


# TEST 2: Unauthorized embedding storage blocked.

expect_error(
    lambda: save_feedback_embedding(
        feedback_id,
        other_user,
        vector,
        EMBEDDING_MODEL,
    ),
    ValueError,
    "Unauthorized embedding storage blocked",
)


# TEST 3: Invalid embedding blocked.

expect_error(
    lambda: save_feedback_embedding(
        feedback_id,
        username,
        [],
        EMBEDDING_MODEL,
    ),
    ValueError,
    "Empty embedding blocked",
)


# TEST 4: Store valid embedding.

stored = save_feedback_embedding(
    feedback_id,
    username,
    vector,
    EMBEDDING_MODEL,
)

assert stored["embedding_ready"] is True
assert stored["embedding_dimensions"] == 3072

print("PASS: Embedding persisted successfully")


# TEST 5: Retrieve stored embedding.

records = list_verified_feedback(username)

assert len(records) == 1

record = records[0]

assert record["embedding_model"] == EMBEDDING_MODEL
assert record["embedding_json"] == vector

print("PASS: Stored embedding retrieved accurately")


# TEST 6: Prevent duplicate embedding updates.

expect_error(
    lambda: save_feedback_embedding(
        feedback_id,
        username,
        vector,
        EMBEDDING_MODEL,
    ),
    ValueError,
    "Duplicate embedding update blocked",
)


# TEST 7: Verify user isolation.

assert not list_verified_feedback(other_user)

print("PASS: Embedding user isolation enforced")


# TEST 8: Revoke feedback and verify exclusion.

revoke_feedback(feedback_id, username)

assert not list_verified_feedback(username)

print("PASS: Revoked embedding excluded from retrieval")


# TEST 9: Prevent embedding updates after revocation.

expect_error(
    lambda: save_feedback_embedding(
        feedback_id,
        username,
        vector,
        EMBEDDING_MODEL,
    ),
    ValueError,
    "Revoked feedback embedding update blocked",
)

print("\nALL 9 EMBEDDING TESTS PASSED")

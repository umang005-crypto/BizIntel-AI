from uuid import uuid4

from agent1.approval_store import (
    create_approval,
    edit_approval,
    approve_query,
    claim_approved_query,
)

from agent1.result_store import save_execution_result

from agent1.feedback_store import (
    create_verified_feedback,
    save_feedback_embedding,
    revoke_feedback,
)

from agent1.business_analytics import analyze_results
from agent1.agent_controller import generate_sql_for_review
from agent1.tools import execute_sql

from rag.feedback_embeddings import (
    generate_feedback_embedding,
    EMBEDDING_MODEL,
)

from rag.feedback_retriever import retrieve_verified_feedback


username = f"test_combined_{uuid4().hex[:8]}"
other_user = f"test_other_{uuid4().hex[:8]}"

question = (
    "Show completed sales revenue by product category."
)

original_sql = """
SELECT p.category,
       SUM(oi.quantity * oi.price) AS revenue
FROM products p
JOIN order_items oi
    ON p.product_id = oi.product_id
GROUP BY p.category;
"""

corrected_sql = """
SELECT p.category,
       SUM(oi.quantity * oi.price) AS revenue
FROM products p
JOIN order_items oi
    ON p.product_id = oi.product_id
JOIN orders o
    ON oi.order_id = o.order_id
WHERE o.status = 'Completed'
GROUP BY p.category
ORDER BY revenue DESC;
"""

explanation = (
    "Completed sales revenue must include only completed "
    "orders. Join orders using order_id and filter "
    "orders.status = 'Completed'."
)

proposal = {
    "status": "pending_approval",
    "question": question,
    "sql": original_sql,
    "rag_used": False,
    "rag_sources": [],
}

feedback_id = None

try:

    # TEST 1: Create and correct a proposal.

    approval = create_approval(username, proposal)
    approval_id = approval["approval_id"]

    edited = edit_approval(
        approval_id,
        username,
        approval["revision"],
        corrected_sql,
        explanation,
    )

    revision = edited["revision"]

    approve_query(
        approval_id,
        username,
        revision,
    )

    claimed = claim_approved_query(
        approval_id,
        username,
        revision,
    )

    columns, rows = execute_sql(
        claimed["approved_sql"],
        allowed_tables=[
            "customers",
            "products",
            "orders",
            "order_items",
        ],
    )

    save_execution_result(
        approval_id,
        username,
        revision,
        columns,
        rows,
        analyze_results(columns, rows),
    )

    print("PASS: Corrected analysis executed and stored")


    # TEST 2: Create verified feedback.

    feedback = create_verified_feedback(
        approval_id,
        username,
        explanation,
    )

    feedback_id = feedback["feedback_id"]

    vector = generate_feedback_embedding(question)

    save_feedback_embedding(
        feedback_id,
        username,
        vector,
        EMBEDDING_MODEL,
    )

    print("PASS: Verified feedback embedded")


    # TEST 3: Retrieve using a paraphrased question.

    new_question = (
        "Give me category-wise revenue "
        "from completed orders."
    )

    matches = retrieve_verified_feedback(
        new_question,
        username,
    )

    assert matches, "No relevant feedback retrieved"

    assert matches[0]["feedback_id"] == feedback_id

    print("PASS: Relevant historical feedback retrieved")
    print("Similarity:", matches[0]["similarity"])


    # TEST 4: Generate SQL using combined RAG.

    result = generate_sql_for_review(
        new_question,
        feedback_username=username,
        use_verified_feedback=True,
    )

    assert result["status"] == "pending_approval", result

    assert result["feedback_used"] is True

    assert result["static_rag_sources"]

    assert (
        f"verified_feedback:{feedback_id}"
        in result["feedback_sources"]
    )

    print("PASS: Combined RAG generation successful")

    print("\nGenerated SQL:")
    print(result["sql"])

    print("\nStatic sources:")
    print(result["static_rag_sources"])

    print("\nFeedback sources:")
    print(result["feedback_sources"])


    # TEST 5: Human approval remains mandatory.

    assert result["executed"] is False
    assert result["requires_approval"] is True

    print("PASS: Generated SQL not executed")


    # TEST 6: Verify cross-user isolation.

    other_matches = retrieve_verified_feedback(
        new_question,
        other_user,
    )

    assert not other_matches

    print("PASS: Cross-user feedback isolation")


    # TEST 7: Verify opt-out behavior.

    disabled_result = generate_sql_for_review(
        new_question,
        feedback_username=username,
        use_verified_feedback=False,
    )

    assert disabled_result["status"] == "pending_approval"
    assert disabled_result["feedback_used"] is False
    assert disabled_result["feedback_sources"] == []

    print("PASS: Feedback opt-out respected")


    # TEST 8: Revoke feedback.

    revoke_feedback(feedback_id, username)

    assert not retrieve_verified_feedback(
        new_question,
        username,
    )

    feedback_id = None

    print("PASS: Revoked feedback excluded")

    print("\nALL 8 COMBINED RAG TESTS PASSED")

finally:
    # Revoke test feedback even if an assertion fails.
    if feedback_id is not None:
        try:
            revoke_feedback(feedback_id, username)
        except Exception as exc:
            print("Test cleanup warning:", exc)

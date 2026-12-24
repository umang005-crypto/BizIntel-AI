from unittest.mock import patch

from rag.feedback_retriever import (
    cosine_similarity,
    retrieve_verified_feedback,
    format_feedback_context,
    EMBEDDING_MODEL,
)


assert abs(cosine_similarity([1, 0], [1, 0]) - 1) < 1e-9
print("PASS: Identical vectors")


assert abs(cosine_similarity([1, 0], [0, 1])) < 1e-9
print("PASS: Orthogonal vectors")


assert abs(cosine_similarity([1, 0], [-1, 0]) + 1) < 1e-9
print("PASS: Opposite vectors")


try:
    cosine_similarity([1, 0], [1, 0, 0])
except ValueError:
    print("PASS: Dimension mismatch blocked")
else:
    raise AssertionError("Dimension validation failed")


try:
    cosine_similarity([0, 0], [1, 0])
except ValueError:
    print("PASS: Zero vector blocked")
else:
    raise AssertionError("Zero vector validation failed")


def make_record(feedback_id, vector, model=EMBEDDING_MODEL):
    return {
        "feedback_id": feedback_id,
        "question": "Show total orders",
        "approved_sql":
            "SELECT COUNT(*) AS total_orders FROM orders;",
        "analyst_explanation": "Count all orders.",
        "embedding_json": vector,
        "embedding_model": model,
    }


records = [
    make_record(1, [0.8, 0.6]),
    make_record(2, [1, 0]),
    make_record(3, [0, 1]),
    make_record(4, [1, 0], "different-model"),
    make_record(5, [1, 0, 0]),
    make_record(6, None),
]


with patch(
    "rag.feedback_retriever.list_verified_feedback",
    return_value=records,
) as mock_store, patch(
    "rag.feedback_retriever.generate_feedback_embedding",
    return_value=[1, 0],
):

    results = retrieve_verified_feedback(
        "Count orders",
        "test_user",
        k=3,
        min_similarity=0.75,
    )

    mock_store.assert_called_once_with(
        username="test_user",
        limit=500,
    )

    print("PASS: User-specific retrieval requested")

    assert [r["feedback_id"] for r in results] == [2, 1]

    print("PASS: Similarity ranking correct")
    print("PASS: Irrelevant and incompatible vectors excluded")

    context = format_feedback_context(results)

    assert "verified_feedback:2" in context
    assert "SELECT COUNT(*)" in context

    print("PASS: Feedback context formatted")

    top_one = retrieve_verified_feedback(
        "Count orders",
        "test_user",
        k=1,
    )

    assert len(top_one) == 1
    assert top_one[0]["feedback_id"] == 2

    print("PASS: Top-K limit enforced")


with patch(
    "rag.feedback_retriever.list_verified_feedback",
    return_value=[],
), patch(
    "rag.feedback_retriever.generate_feedback_embedding",
) as mock_embedding:

    assert retrieve_verified_feedback(
        "Count orders",
        "test_user",
    ) == []

    mock_embedding.assert_not_called()

    print("PASS: Empty feedback avoids Gemini API call")


print("\nALL 11 FEEDBACK RETRIEVAL CHECKS PASSED")

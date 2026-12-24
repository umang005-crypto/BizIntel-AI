from agent1.feedback_store import (
    get_verified_feedback,
    save_feedback_embedding,
)

from rag.feedback_embeddings import (
    generate_feedback_embedding,
    EMBEDDING_MODEL,
)


def embed_verified_feedback(
    feedback_id: int,
    username: str,
    *,
    consent_to_external_processing: bool = False,
) -> dict:
    """Embed an owned and verified historical question."""

    if consent_to_external_processing is not True:
        raise ValueError(
            "Explicit external processing consent is required."
        )

    record = get_verified_feedback(
        feedback_id,
        username,
    )

    # Avoid duplicate external API requests.
    if record["embedding_ready"]:
        return {
            "feedback_id": feedback_id,
            "embedding_ready": True,
            "embedding_model": record["embedding_model"],
            "embedding_cached": True,
        }

    # Only the stored business question is sent to Gemini.
    vector = generate_feedback_embedding(
        record["question"]
    )

    result = save_feedback_embedding(
        feedback_id,
        username,
        vector,
        EMBEDDING_MODEL,
    )

    result["embedding_cached"] = False

    return result

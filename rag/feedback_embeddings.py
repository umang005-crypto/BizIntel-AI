import math

from rag.retriever import (
    get_embeddings,
    EMBEDDING_MODEL,
)


def generate_feedback_embedding(
    question: str,
) -> list[float]:
    """Generate an embedding for a verified question."""

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > 2000:
        raise ValueError("Question exceeds maximum length.")

    embeddings = get_embeddings()

    vector = embeddings.embed_query(question)

    vector = [float(value) for value in vector]

    if not vector:
        raise ValueError("Empty embedding received.")

    if not all(math.isfinite(v) for v in vector):
        raise ValueError("Invalid embedding values.")

    if not any(v != 0 for v in vector):
        raise ValueError("Zero embedding received.")

    return vector

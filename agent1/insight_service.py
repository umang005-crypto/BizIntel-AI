from agent1.result_store import (
    get_execution_result,
    save_ai_insight,
)

from agent1.ai_insights import generate_ai_insights


def generate_stored_insight(
    approval_id,
    username,
):
    """Generate insights from an owned, persisted analysis."""

    analysis = get_execution_result(
        approval_id,
        username,
    )

    # Reuse existing insights without another API call.
    if analysis.get("ai_insight"):
        return {
            **analysis,
            "insight_cached": True,
        }

    if not analysis["result"]:
        return {
            **analysis,
            "insight_cached": False,
            "insight_message": "No records to interpret.",
        }

    insight = generate_ai_insights(
        question=analysis["question"],
        sql=analysis["sql"],
        columns=analysis["columns"],
        rows=analysis["result"],
        analytics_summary=analysis["analytics_summary"],
    )

    stored = save_ai_insight(
        approval_id,
        username,
        insight,
    )

    return {
        **stored,
        "insight_cached": False,
    }
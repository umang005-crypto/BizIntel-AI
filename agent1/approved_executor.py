import logging

from agent1.approval_store import (
    ALLOWED_TABLES,
    claim_approved_query,
    finish_execution,
)

from agent1.tools import execute_sql
from agent1.business_analytics import analyze_results

from agent1.result_store import (
    save_execution_result,
    get_execution_result,
)

logger = logging.getLogger(__name__)


def execute_approved_query(
    approval_id: str,
    username: str,
    expected_revision: int,
) -> dict:

    # 1. Claim the exact approved SQL revision.
    approval = claim_approved_query(
        approval_id,
        username,
        expected_revision,
    )

    sql = approval["approved_sql"]
    question = approval["question"]

    # 2. Execute using the read-only account.
    try:
        columns, result = execute_sql(
            sql,
            allowed_tables=ALLOWED_TABLES,
        )

    except Exception as exc:

        logger.exception(
            "Approved SQL execution failed: %s",
            approval_id,
        )

        finish_execution(
            approval_id,
            username,
            expected_revision,
            success=False,
            error=str(exc),
        )

        return {
            "status": "failed",
            "approval_id": approval_id,
            "executed": False,
            "error": "Approved query execution failed.",
        }

    # 3. Calculate deterministic analytical facts.
    analytics_summary = {}

    try:
        analytics_summary = analyze_results(
            columns,
            result,
            additive_metrics=(),
        )

    except Exception:
        logger.exception(
            "Analytics generation failed: %s",
            approval_id,
        )

    # 4. Persist results and execution status atomically.
    try:
        save_execution_result(
            approval_id,
            username,
            expected_revision,
            columns,
            result,
            analytics_summary,
        )

    except Exception:

        logger.exception(
            "Result persistence failed: %s",
            approval_id,
        )

        # Check whether the transaction committed
        # before a connection failure occurred.
        try:
            stored = get_execution_result(
                approval_id,
                username,
            )

            stored["rag_used"] = approval["rag_used"]
            stored["rag_sources"] = approval["rag_sources"]

            return stored

        except LookupError:
            finish_execution(
                approval_id,
                username,
                expected_revision,
                success=False,
                error="Result persistence failed.",
            )

        except Exception:
            logger.exception(
                "Unable to verify persistence status."
            )

        return {
            "status": "failed",
            "approval_id": approval_id,
            "executed": True,
            "error": (
                "SQL ran, but result persistence "
                "could not be confirmed."
            ),
        }

    # 5. Return the successful analysis.
    logger.info(
        "Approved SQL executed and persisted: %s",
        approval_id,
    )

    return {
        "status": "executed",
        "approval_id": approval_id,
        "revision": expected_revision,
        "question": question,
        "sql": sql,
        "columns": columns,
        "result": result,
        "row_count": len(result),
        "executed": True,
        "human_approved": True,
        "rag_used": approval["rag_used"],
        "rag_sources": approval["rag_sources"],
        "analytics_summary": analytics_summary,
        "ai_insight": None,
    }
import json
from datetime import date, datetime
from decimal import Decimal

import pymysql

from practice.config import DB_APP_CONFIG


def json_serializer(value):
    """Serialize MySQL values without losing decimal precision."""

    if isinstance(value, Decimal):
        return str(value)

    if isinstance(value, (datetime, date)):
        return value.isoformat()

    raise TypeError(
        f"Unsupported JSON type: {type(value).__name__}"
    )


def save_execution_result(
    approval_id,
    username,
    revision,
    columns,
    rows,
    analytics_summary,
):
    """
    Store results and mark execution completed
    within a single database transaction.
    """

    connection = pymysql.connect(**DB_APP_CONFIG)

    try:
        with connection.cursor() as cursor:

            # Lock the approval record.
            cursor.execute(
                """
                SELECT approval_id
                FROM sql_approvals
                WHERE approval_id = %s
                  AND username = %s
                  AND revision = %s
                  AND status = 'executing'
                FOR UPDATE
                """,
                (approval_id, username, revision),
            )

            if cursor.fetchone() is None:
                raise ValueError(
                    "No matching executing approval."
                )

            # Persist the actual SQL result.
            cursor.execute(
                """
                INSERT INTO analysis_results (
                    approval_id,
                    revision,
                    columns_json,
                    result_json,
                    analytics_json,
                    row_count
                )
                VALUES (%s, %s, %s, %s, %s, %s)
                """,
                (
                    approval_id,
                    revision,
                    json.dumps(columns),
                    json.dumps(
                        rows,
                        default=json_serializer,
                        allow_nan=False,
                    ),
                    json.dumps(
                        analytics_summary,
                        default=json_serializer,
                        allow_nan=False,
                    ),
                    len(rows),
                ),
            )

            # Mark execution completed.
            cursor.execute(
                """
                UPDATE sql_approvals
                SET status = 'executed',
                    executed_at = CURRENT_TIMESTAMP,
                    execution_error = NULL
                WHERE approval_id = %s
                  AND username = %s
                  AND revision = %s
                  AND status = 'executing'
                """,
                (approval_id, username, revision),
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    "Execution status update failed."
                )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def get_execution_result(approval_id, username):
    """Retrieve a stored result belonging to the user."""

    connection = pymysql.connect(
        **DB_APP_CONFIG,
        cursorclass=pymysql.cursors.DictCursor,
    )

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    r.approval_id,
                    r.revision,
                    a.question,
                    a.approved_sql AS `sql`,
                    r.columns_json,
                    r.result_json,
                    r.analytics_json,
                    r.row_count,
                    r.ai_insight,
                    r.ai_generated_at,
                    r.created_at
                FROM analysis_results r
                JOIN sql_approvals a
                    ON r.approval_id = a.approval_id
                WHERE r.approval_id = %s
                  AND a.username = %s
                  AND a.status = 'executed'
                  AND a.revision = r.revision
                """,
                (approval_id, username),
            )

            record = cursor.fetchone()

            if record is None:
                raise LookupError(
                    "Analysis result not found."
                )

            record["columns"] = json.loads(
                record.pop("columns_json")
            )

            record["result"] = json.loads(
                record.pop("result_json")
            )

            record["analytics_summary"] = json.loads(
                record.pop("analytics_json")
            )

            record["status"] = "executed"
            record["executed"] = True
            record["human_approved"] = True

            return record

    finally:
        connection.close()

def save_ai_insight(
    approval_id,
    username,
    insight,
):
    """Store AI interpretation for an owned executed result."""

    if not isinstance(insight, str) or not insight.strip():
        raise ValueError("AI insight cannot be empty.")

    connection = pymysql.connect(**DB_APP_CONFIG)

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                UPDATE analysis_results r
                JOIN sql_approvals a
                    ON r.approval_id = a.approval_id
                SET
                    r.ai_insight = %s,
                    r.ai_generated_at = CURRENT_TIMESTAMP
                WHERE r.approval_id = %s
                  AND a.username = %s
                  AND a.status = 'executed'
                  AND a.revision = r.revision
                  AND r.ai_insight IS NULL
                """,
                (insight, approval_id, username),
            )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return get_execution_result(
        approval_id,
        username,
    )

def list_execution_results(
    username,
    limit=20,
    offset=0,
):
    """Retrieve an analyst's completed analysis history."""

    limit = max(1, min(int(limit), 100))
    offset = max(0, int(offset))

    connection = pymysql.connect(
        **DB_APP_CONFIG,
        cursorclass=pymysql.cursors.DictCursor,
    )

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                """
                SELECT
                    a.approval_id,
                    a.question,
                    a.revision,
                    a.status,
                    r.row_count,
                    r.created_at,
                    r.ai_generated_at,
                    (r.ai_insight IS NOT NULL)
                        AS has_ai_insight
                FROM analysis_results r
                JOIN sql_approvals a
                    ON r.approval_id = a.approval_id
                WHERE a.username = %s
                  AND a.status = 'executed'
                  AND a.revision = r.revision
                ORDER BY
                    r.created_at DESC,
                    r.approval_id DESC
                LIMIT %s OFFSET %s
                """,
                (username, limit, offset),
            )

            records = cursor.fetchall()

            for record in records:
                record["has_ai_insight"] = bool(
                    record["has_ai_insight"]
                )

            return records

    finally:
        connection.close()

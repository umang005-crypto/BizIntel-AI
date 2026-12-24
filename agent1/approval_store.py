import json
import uuid
import logging

import pymysql

from practice.config import DB_APP_CONFIG
from practice.sql_validator import validate_sql

logger = logging.getLogger(__name__)

ALLOWED_TABLES = [
    "customers",
    "products",
    "orders",
    "order_items",
]


def get_connection():
    """Connect using the restricted application account."""

    return pymysql.connect(
        **DB_APP_CONFIG,
        cursorclass=pymysql.cursors.DictCursor,
    )


def create_approval(
    username: str,
    proposal: dict,
) -> dict:
    """Store a validated SQL proposal for human review."""

    if not username or not username.strip():
        raise ValueError("Username is required.")

    if proposal.get("status") != "pending_approval":
        raise ValueError("Invalid SQL proposal.")

    question = proposal["question"]
    sql = proposal["sql"]

    # Independently validate before storing.
    valid, message = validate_sql(
        sql,
        allowed_tables=ALLOWED_TABLES,
    )

    if not valid:
        raise ValueError(message)

    approval_id = str(uuid.uuid4())

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                INSERT INTO sql_approvals (
                    approval_id,
                    username,
                    question,
                    original_sql,
                    proposed_sql,
                    revision,
                    status,
                    rag_used,
                    rag_sources,
                    validation_message,
                    expires_at
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    1, 'pending', %s, %s, %s,
                    DATE_ADD(
                        CURRENT_TIMESTAMP,
                        INTERVAL 30 MINUTE
                    )
                )
                """,
                (
                    approval_id,
                    username,
                    question,
                    sql,
                    sql,
                    bool(proposal.get("rag_used", False)),
                    json.dumps(
                        proposal.get("rag_sources", [])
                    ),
                    message,
                ),
            )

        connection.commit()

        logger.info(
            "SQL approval created: %s",
            approval_id,
        )

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return get_approval(approval_id, username)


def get_approval(
    approval_id: str,
    username: str,
) -> dict:
    """Retrieve a proposal belonging to this analyst."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                """
                SELECT *,
                    (
                        expires_at <= CURRENT_TIMESTAMP
                    ) AS is_expired
                FROM sql_approvals
                WHERE approval_id = %s
                  AND username = %s
                """,
                (approval_id, username),
            )

            approval = cursor.fetchone()

        if approval is None:
            raise LookupError("SQL proposal not found.")

        if isinstance(approval["rag_sources"], str):
            approval["rag_sources"] = json.loads(
                approval["rag_sources"]
            )

        return approval

    finally:
        connection.close()

def _update_approval(
    query: str,
    params: tuple,
    approval_id: str,
    username: str,
) -> dict:
    """Perform a guarded approval state transition."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(query, params)

            if cursor.rowcount != 1:
                raise ValueError(
                    "Action denied: proposal not found, "
                    "expired, outdated, or in an invalid state."
                )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

    return get_approval(approval_id, username)

def edit_approval(
    approval_id: str,
    username: str,
    expected_revision: int,
    edited_sql: str,
    feedback: str = "",
) -> dict:
    """Validate and store an analyst's revised SQL."""

    if not isinstance(edited_sql, str) or not edited_sql.strip():
        raise ValueError("SQL cannot be empty.")

    valid, message = validate_sql(
        edited_sql,
        allowed_tables=ALLOWED_TABLES,
    )

    if not valid:
        raise ValueError(message)

    return _update_approval(
        """
        UPDATE sql_approvals
        SET proposed_sql = %s,
            revision = revision + 1,
            approved_sql = NULL,
            approved_at = NULL,
            analyst_feedback = %s,
            validation_message = %s
        WHERE approval_id = %s
          AND username = %s
          AND revision = %s
          AND status = 'pending'
          AND expires_at > CURRENT_TIMESTAMP
        """,
        (
            edited_sql,
            feedback,
            message,
            approval_id,
            username,
            expected_revision,
        ),
        approval_id,
        username,
    )

def approve_query(
    approval_id: str,
    username: str,
    expected_revision: int,
) -> dict:
    """Approve one exact version of a SQL proposal."""

    approval = get_approval(
        approval_id,
        username,
    )

    if approval["status"] != "pending":
        raise ValueError("Proposal is not pending.")

    if approval["is_expired"]:
        raise ValueError("Proposal has expired.")

    if approval["revision"] != expected_revision:
        raise ValueError("Proposal revision has changed.")

    sql = approval["proposed_sql"]

    valid, message = validate_sql(
        sql,
        allowed_tables=ALLOWED_TABLES,
    )

    if not valid:
        raise ValueError(message)

    return _update_approval(
        """
        UPDATE sql_approvals
        SET approved_sql = proposed_sql,
            status = 'approved',
            approved_at = CURRENT_TIMESTAMP,
            validation_message = %s
        WHERE approval_id = %s
          AND username = %s
          AND revision = %s
          AND status = 'pending'
          AND expires_at > CURRENT_TIMESTAMP
          AND BINARY proposed_sql = BINARY %s
        """,
        (
            message,
            approval_id,
            username,
            expected_revision,
            sql,
        ),
        approval_id,
        username,
    )

def reject_query(
    approval_id: str,
    username: str,
    expected_revision: int,
    feedback: str = "",
) -> dict:
    """Reject a pending SQL proposal."""

    return _update_approval(
        """
        UPDATE sql_approvals
        SET status = 'rejected',
            analyst_feedback = %s,
            approved_sql = NULL
        WHERE approval_id = %s
          AND username = %s
          AND revision = %s
          AND status = 'pending'
          AND expires_at > CURRENT_TIMESTAMP
        """,
        (
            feedback,
            approval_id,
            username,
            expected_revision,
        ),
        approval_id,
        username,
    )

def claim_approved_query(
    approval_id: str,
    username: str,
    expected_revision: int,
) -> dict:
    """Atomically claim an approved query for execution."""

    approval = get_approval(approval_id, username)

    if approval["status"] != "approved":
        raise ValueError("Query is not approved.")

    if approval["is_expired"]:
        raise ValueError("Approval has expired.")

    if approval["revision"] != expected_revision:
        raise ValueError("Approval revision mismatch.")

    sql = approval["approved_sql"]

    if not sql:
        raise ValueError("Approved SQL is missing.")

    if sql != approval["proposed_sql"]:
        raise ValueError("Approved SQL integrity check failed.")

    valid, message = validate_sql(
        sql,
        allowed_tables=ALLOWED_TABLES,
    )

    if not valid:
        raise ValueError(message)

    return _update_approval(
        """
        UPDATE sql_approvals
        SET status = 'executing'
        WHERE approval_id = %s
          AND username = %s
          AND revision = %s
          AND status = 'approved'
          AND expires_at > CURRENT_TIMESTAMP
          AND BINARY approved_sql = BINARY %s
          AND BINARY proposed_sql = BINARY %s
        """,
        (
            approval_id,
            username,
            expected_revision,
            sql,
            sql,
        ),
        approval_id,
        username,
    )

def finish_execution(
    approval_id: str,
    username: str,
    expected_revision: int,
    success: bool,
    error: str = "",
) -> dict:
    """Record the final execution outcome."""

    final_status = "executed" if success else "failed"

    return _update_approval(
        """
        UPDATE sql_approvals
        SET status = %s,
            execution_error = %s,
            executed_at = CASE
                WHEN %s = 'executed'
                THEN CURRENT_TIMESTAMP
                ELSE NULL
            END
        WHERE approval_id = %s
          AND username = %s
          AND revision = %s
          AND status = 'executing'
        """,
        (
            final_status,
            None if success else error[:2000],
            final_status,
            approval_id,
            username,
            expected_revision,
        ),
        approval_id,
        username,
    )

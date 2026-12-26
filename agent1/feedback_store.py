import json
import logging

import pymysql

from practice.config import DB_APP_CONFIG, DB_PROVIDER
from practice.sql_validator import validate_sql
from agent1.approval_store import ALLOWED_TABLES

logger = logging.getLogger(__name__)



def _feedback_read_query(query):
    if DB_PROVIDER == "tidb":
        for column in (
            "embedding_json",
            "embedding_model",
            "status",
            "revoked_at",
        ):
            query = query.replace(
                f"f.{column}", f"m.{column}"
            )

        query = query.replace(
            "FROM verified_feedback f",
            """FROM verified_feedback f
                JOIN feedback_metadata m
                    ON f.feedback_id = m.feedback_id"""
        )

    return query


def _feedback_insert_query(query):
    if DB_PROVIDER == "tidb":
        query = query.replace(
            "analyst_explanation,\n                    status",
            "analyst_explanation"
        ).replace(
            "VALUES (%s, %s, %s, 'verified')",
            "VALUES (%s, %s, %s)"
        )

    return query


def _feedback_update_query(query):
    if DB_PROVIDER == "tidb":
        query = query.replace(
            "UPDATE verified_feedback",
            """UPDATE feedback_metadata m
                JOIN verified_feedback f
                    ON m.feedback_id = f.feedback_id"""
        ).replace(
            "WHERE feedback_id = %s",
            "WHERE m.feedback_id = %s"
        ).replace(
            "AND verified_by = %s",
            "AND f.verified_by = %s"
        )

    return query


def get_connection():
    return pymysql.connect(
        **DB_APP_CONFIG,
        cursorclass=pymysql.cursors.DictCursor,
    )


def create_verified_feedback(
    approval_id: str,
    username: str,
    explanation: str,
) -> dict:
    """Register an explicitly verified analysis."""

    explanation = explanation.strip()

    if not explanation:
        raise ValueError("Analyst explanation is required.")

    if len(explanation) > 2000:
        raise ValueError("Explanation exceeds 2000 characters.")

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            # Verify ownership and successful execution.
            cursor.execute(
                """
                SELECT
                    a.approval_id,
                    a.question,
                    a.approved_sql,
                    a.revision
                FROM sql_approvals a
                JOIN analysis_results r
                    ON a.approval_id = r.approval_id
                WHERE a.approval_id = %s
                  AND a.username = %s
                  AND a.status = 'executed'
                  AND a.revision = r.revision
                FOR UPDATE
                """,
                (approval_id, username),
            )

            analysis = cursor.fetchone()

            if analysis is None:
                raise LookupError(
                    "Verified analysis not found."
                )

            # Independently revalidate the approved SQL.
            valid, message = validate_sql(
                analysis["approved_sql"],
                allowed_tables=ALLOWED_TABLES,
            )

            if not valid:
                raise ValueError(message)

            # Store feedback without generating embeddings.
            cursor.execute(
                _feedback_insert_query("""
                INSERT INTO verified_feedback (
                    approval_id,
                    verified_by,
                    analyst_explanation,
                    status
                )
                VALUES (%s, %s, %s, 'verified')
                """),
                (
                    approval_id,
                    username,
                    explanation,
                ),
            )

            feedback_id = cursor.lastrowid

            if DB_PROVIDER == "tidb":
                cursor.execute(
                    """
                    INSERT INTO feedback_metadata (
                        feedback_id, status
                    )
                    VALUES (%s, 'verified')
                    """,
                    (feedback_id,),
                )

        connection.commit()

        logger.info(
            "Verified feedback created: %s",
            feedback_id,
        )

        return {
            "feedback_id": feedback_id,
            "approval_id": approval_id,
            "status": "verified",
            "embedding_ready": False,
        }

    except pymysql.err.IntegrityError as exc:

        connection.rollback()

        if exc.args[0] == 1062:
            raise ValueError(
                "Feedback already exists for this analysis."
            ) from None

        raise

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def list_verified_feedback(
    username: str,
    limit: int = 100,
) -> list:
    """Retrieve user-specific verified feedback."""

    limit = max(1, min(int(limit), 500))

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                _feedback_read_query("""
                SELECT
                    f.feedback_id,
                    f.approval_id,
                    a.question,
                    a.original_sql,
                    a.approved_sql,
                    f.analyst_explanation,
                    f.embedding_json,
                    f.embedding_model,
                    f.created_at
                FROM verified_feedback f
                JOIN sql_approvals a
                    ON f.approval_id = a.approval_id
                JOIN analysis_results r
                    ON f.approval_id = r.approval_id
                WHERE f.verified_by = %s
                  AND a.username = %s
                  AND f.status = 'verified'
                  AND a.status = 'executed'
                  AND a.revision = r.revision
                ORDER BY f.created_at DESC,
                         f.feedback_id DESC
                LIMIT %s
                """),
                (username, username, limit),
            )

            records = list(cursor.fetchall())

            for record in records:

                if record["embedding_json"] is not None:
                    record["embedding_json"] = json.loads(
                        record["embedding_json"]
                    )

            return records

    finally:
        connection.close()

def revoke_feedback(
    feedback_id: int,
    username: str,
) -> dict:
    """Remove feedback from future retrieval eligibility."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                _feedback_update_query("""
                UPDATE verified_feedback
                SET
                    status = 'revoked',
                    revoked_at = CURRENT_TIMESTAMP
                WHERE feedback_id = %s
                  AND verified_by = %s
                  AND status = 'verified'
                """),
                (feedback_id, username),
            )

            if cursor.rowcount != 1:
                raise LookupError(
                    "Active feedback not found."
                )

        connection.commit()

        return {
            "feedback_id": feedback_id,
            "status": "revoked",
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def save_feedback_embedding(
    feedback_id: int,
    username: str,
    embedding: list,
    embedding_model: str,
) -> dict:
    """Persist an embedding for owned, verified feedback."""

    import math

    if not embedding:
        raise ValueError("Embedding cannot be empty.")

    embedding = [float(v) for v in embedding]

    if not all(math.isfinite(v) for v in embedding):
        raise ValueError("Invalid embedding values.")

    if not any(v != 0 for v in embedding):
        raise ValueError("Zero embedding is invalid.")

    if not embedding_model.strip():
        raise ValueError("Embedding model is required.")

    connection = get_connection()

    try:
        with connection.cursor() as cursor:

            cursor.execute(
                _feedback_update_query("""
                UPDATE verified_feedback
                SET
                    embedding_json = %s,
                    embedding_model = %s
                WHERE feedback_id = %s
                  AND verified_by = %s
                  AND status = 'verified'
                  AND embedding_json IS NULL
                """),
                (
                    json.dumps(
                        embedding,
                        allow_nan=False,
                    ),
                    embedding_model,
                    feedback_id,
                    username,
                ),
            )

            if cursor.rowcount != 1:
                raise ValueError(
                    "Feedback unavailable or already embedded."
                )

        connection.commit()

        return {
            "feedback_id": feedback_id,
            "embedding_ready": True,
            "embedding_model": embedding_model,
            "embedding_dimensions": len(embedding),
        }

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def get_verified_feedback(
    feedback_id: int,
    username: str,
) -> dict:
    """Retrieve one active feedback record owned by the analyst."""

    connection = get_connection()

    try:
        with connection.cursor() as cursor:
            cursor.execute(
                _feedback_read_query("""
                SELECT
                    f.feedback_id,
                    f.approval_id,
                    a.question,
                    a.approved_sql,
                    f.analyst_explanation,
                    f.status,
                    f.embedding_model,
                    (f.embedding_json IS NOT NULL)
                        AS embedding_ready,
                    f.created_at
                FROM verified_feedback f
                JOIN sql_approvals a
                    ON f.approval_id = a.approval_id
                JOIN analysis_results r
                    ON f.approval_id = r.approval_id
                WHERE f.feedback_id = %s
                    AND f.verified_by = %s
                    AND a.username = %s
                    AND f.status = 'verified'
                    AND a.status = 'executed'
                    AND a.revision = r.revision
                """),
                (feedback_id, username, username),
            )

            record = cursor.fetchone()

            if record is None:
                raise LookupError(
                    "Active feedback not found."
                )

            record["embedding_ready"] = bool(
                record["embedding_ready"]
            )

            return record

    finally:
        connection.close()

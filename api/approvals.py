import logging
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, ConfigDict, StrictBool
from fastapi import Query
from agent1.result_store import list_execution_results

from api.dependencies import get_current_user
from api.analytics_limits import enforce_analytics_limit
from database.user_models import User
from agent1.result_store import get_execution_result

from agent1.agent_controller import generate_sql_for_review
from agent1.insight_service import generate_stored_insight

from agent1.approval_store import (
    create_approval,
    get_approval,
    edit_approval,
    approve_query,
    reject_query,
)

from agent1.approved_executor import execute_approved_query

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/approvals",
    tags=["Human SQL Approval"],
)


# ==========================================
# Request models
# ==========================================

class GenerateRequest(BaseModel):
    use_verified_feedback: StrictBool = False
    model_config = ConfigDict(extra="forbid")

    question: str = Field(
        min_length=1,
        max_length=2000,
    )


class RevisionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    revision: int = Field(ge=1)


class EditRequest(RevisionRequest):
    sql: str = Field(
        min_length=1,
        max_length=20000,
    )

    feedback: str = Field(
        default="",
        max_length=2000,
    )


class DecisionRequest(RevisionRequest):
    decision: Literal["approve", "reject"]

    feedback: str = Field(
        default="",
        max_length=2000,
    )


# ==========================================
# Error handling
# ==========================================

def perform_action(function, *args, **kwargs):
    try:
        return function(*args, **kwargs)

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail="SQL proposal not found.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("Approval operation failed")

        raise HTTPException(
            status_code=500,
            detail="Approval operation failed.",
        ) from exc


# ==========================================
# 1. Generate SQL
# ==========================================

@router.post("/generate", status_code=201)
def generate_proposal(
    payload: GenerateRequest,
    user: User = Depends(get_current_user),
):
    enforce_analytics_limit(user.id, "generate")

    proposal = generate_sql_for_review(
        payload.question,
        feedback_username=f"user:{user.id}",
        use_verified_feedback=payload.use_verified_feedback,
    )

    if proposal.get("status") != "pending_approval":
        raise HTTPException(
            status_code=422,
            detail="Unable to generate a valid SQL proposal.",
        )

    return perform_action(
        create_approval,
        f"user:{user.id}",
        proposal,
    )


# ==========================================
# 2. Retrieve proposal
# ==========================================
@router.get("/history")
def retrieve_analysis_history(
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    user: User = Depends(get_current_user),
):
    """Retrieve the authenticated analyst's saved analyses."""

    username = f"user:{user.id}"

    records = perform_action(
        lambda: list_execution_results(
            username=username,
            limit=limit,
            offset=offset,
        )
    )

    return {
        "records": records,
        "count": len(records),
        "limit": limit,
        "offset": offset,
    }


@router.get("/{approval_id}")
def retrieve_proposal(
    approval_id: UUID,
    user: User = Depends(get_current_user),
):
    return perform_action(
        get_approval,
        str(approval_id),
        f"user:{user.id}",
    )


# ==========================================
# 3. Edit SQL
# ==========================================

@router.patch("/{approval_id}/edit")
def edit_proposal(
    approval_id: UUID,
    payload: EditRequest,
    user: User = Depends(get_current_user),
):
    return perform_action(
        edit_approval,
        str(approval_id),
        f"user:{user.id}",
        payload.revision,
        payload.sql,
        payload.feedback,
    )


# ==========================================
# 4. Approve or reject
# ==========================================

@router.post("/{approval_id}/decision")
def decide_proposal(
    approval_id: UUID,
    payload: DecisionRequest,
    user: User = Depends(get_current_user),
):
    if payload.decision == "approve":
        return perform_action(
            approve_query,
            str(approval_id),
            f"user:{user.id}",
            payload.revision,
        )

    return perform_action(
        reject_query,
        str(approval_id),
        f"user:{user.id}",
        payload.revision,
        payload.feedback,
    )


# ==========================================
# 5. Execute approved SQL
# ==========================================

@router.post("/{approval_id}/execute")
def execute_proposal(
    approval_id: UUID,
    payload: RevisionRequest,
    user: User = Depends(get_current_user),
):
    enforce_analytics_limit(user.id, "execute")

    result = perform_action(
        execute_approved_query,
        str(approval_id),
        f"user:{user.id}",
        payload.revision,
    )

    if result["status"] == "failed":
        raise HTTPException(
            status_code=500,
            detail="Approved SQL execution failed.",
        )

    return result

@router.get("/{approval_id}/result")
def retrieve_analysis_result(
    approval_id: str,
    user: User = Depends(get_current_user),
):
    """Retrieve a previously executed analysis."""

    username = f"user:{user.id}"

    return perform_action(
        lambda: get_execution_result(
            approval_id,
            username,
        )
    )

class InsightRequest(BaseModel):
    consent_to_external_processing: Literal[True]


@router.post("/{approval_id}/insights")
def generate_analysis_insights(
    approval_id: str,
    request: InsightRequest,
    user: User = Depends(get_current_user),
):
    """Generate AI insights from stored approved results."""

    enforce_analytics_limit(user.id, "insights")

    username = f"user:{user.id}"

    try:
        return generate_stored_insight(
            approval_id,
            username,
        )

    except LookupError:
        raise HTTPException(
            status_code=404,
            detail="Analysis result not found.",
        )

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="AI insight generation unavailable.",
        )

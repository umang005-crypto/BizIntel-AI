import logging

from typing import Literal
from uuid import UUID

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    Path,
)

from pydantic import BaseModel, ConfigDict, Field

from api.dependencies import get_current_user
from api.analytics_limits import enforce_analytics_limit
from database.user_models import User

from agent1.feedback_store import (
    create_verified_feedback,
    list_verified_feedback,
    get_verified_feedback,
    revoke_feedback,
)

from agent1.feedback_service import (
    embed_verified_feedback,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    tags=["Verified Analyst Feedback"]
)


class VerifyRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    explanation: str = Field(
        min_length=1,
        max_length=2000,
    )

    business_correctness_confirmed: Literal[True]


class EmbedRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    consent_to_external_processing: Literal[True]


def feedback_action(function, *args, **kwargs):

    try:
        return function(*args, **kwargs)

    except LookupError as exc:
        raise HTTPException(
            status_code=404,
            detail="Feedback or analysis not found.",
        ) from exc

    except ValueError as exc:
        raise HTTPException(
            status_code=409,
            detail=str(exc),
        ) from exc

    except Exception as exc:
        logger.exception("Feedback operation failed")

        raise HTTPException(
            status_code=500,
            detail="Feedback operation failed.",
        ) from exc


# ==========================================
# 1. Verify an executed analysis
# ==========================================

@router.post(
    "/approvals/{approval_id}/verify",
    status_code=201,
)
def verify_analysis(
    approval_id: UUID,
    payload: VerifyRequest,
    user: User = Depends(get_current_user),
):

    return feedback_action(
        create_verified_feedback,
        str(approval_id),
        f"user:{user.id}",
        payload.explanation,
    )


# ==========================================
# 2. List verified feedback
# ==========================================

@router.get("/feedback")
def retrieve_feedback_list(
    limit: int = Query(default=100, ge=1, le=500),
    user: User = Depends(get_current_user),
):

    records = feedback_action(
        list_verified_feedback,
        username=f"user:{user.id}",
        limit=limit,
    )

    # Never expose raw embedding vectors.
    safe_records = []

    for record in records:
        safe_record = dict(record)

        vector = safe_record.pop(
            "embedding_json",
            None,
        )

        safe_record["embedding_ready"] = (
            vector is not None
        )

        safe_records.append(safe_record)

    return {
        "records": safe_records,
        "count": len(safe_records),
    }


# ==========================================
# 3. Retrieve one feedback record
# ==========================================

@router.get("/feedback/{feedback_id}")
def retrieve_feedback(
    feedback_id: int = Path(gt=0),
    user: User = Depends(get_current_user),
):

    return feedback_action(
        get_verified_feedback,
        feedback_id,
        f"user:{user.id}",
    )


# ==========================================
# 4. Generate feedback embedding
# ==========================================

@router.post("/feedback/{feedback_id}/embed")
def embed_feedback(
    payload: EmbedRequest,
    feedback_id: int = Path(gt=0),
    user: User = Depends(get_current_user),
):

    enforce_analytics_limit(user.id, "embed")

    return feedback_action(
        embed_verified_feedback,
        feedback_id,
        f"user:{user.id}",
        consent_to_external_processing=(
            payload.consent_to_external_processing
        ),
    )


# ==========================================
# 5. Revoke verified feedback
# ==========================================

@router.post("/feedback/{feedback_id}/revoke")
def revoke_verified_feedback(
    feedback_id: int = Path(gt=0),
    user: User = Depends(get_current_user),
):

    return feedback_action(
        revoke_feedback,
        feedback_id,
        f"user:{user.id}",
    )

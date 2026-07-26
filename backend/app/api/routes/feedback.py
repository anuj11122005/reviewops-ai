import logging
from typing import Any

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.db.models.feedback import Feedback
from app.schemas.feedback import FeedbackCreate, FeedbackResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/feedback", tags=["feedback"])


@router.get("/", response_model=list[FeedbackResponse])
def get_feedback_list(
    skip: int = 0, limit: int = 50, db: Session = Depends(get_db)
) -> Any:
    """Get list of feedback entries."""
    return (
        db.query(Feedback).order_by(Feedback.id.desc()).offset(skip).limit(limit).all()
    )


@router.post("/", response_model=FeedbackResponse)
def submit_feedback(
    feedback_in: FeedbackCreate,
    db: Session = Depends(get_db),
) -> Any:
    """Submit user feedback for an AI suggestion."""
    from fastapi import HTTPException

    # Enforce uniqueness (first submission is final)
    existing = (
        db.query(Feedback)
        .filter(
            Feedback.pull_request_id == feedback_in.pull_request_id,
            Feedback.category == feedback_in.category,
            Feedback.target_identifier == feedback_in.target_identifier,
        )
        .first()
    )

    if existing:
        raise HTTPException(
            status_code=409,
            detail={
                "message": "Feedback already submitted for this item.",
                "accepted": existing.accepted,
            },
        )

    feedback = Feedback(
        pull_request_id=feedback_in.pull_request_id,
        category=feedback_in.category,
        target_identifier=feedback_in.target_identifier,
        accepted=feedback_in.accepted,
        comment=feedback_in.comment,
    )
    db.add(feedback)
    db.commit()
    db.refresh(feedback)

    logger.info(
        f"Feedback recorded: PR {feedback.pull_request_id}, "
        f"Category: {feedback.category}, Accepted: {feedback.accepted}"
    )
    return FeedbackResponse.model_validate(feedback)


@router.get("/stats", response_model=dict[str, Any])
def get_feedback_stats(db: Session = Depends(get_db)) -> Any:
    """Get overall feedback statistics."""
    total = db.query(Feedback).count()
    accepted = db.query(Feedback).filter(Feedback.accepted).count()
    rejected = total - accepted

    return {
        "total": total,
        "accepted": accepted,
        "rejected": rejected,
        "acceptance_rate": (accepted / total) if total > 0 else 0.0,
    }

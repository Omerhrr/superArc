"""Submissions HTTP API."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.db import get_db
from core.security import get_current_user
from modules.accounts.models import User
from modules.submissions.models import Submission
from modules.submissions.service import review_submission

router = APIRouter(tags=["submissions"])


@router.post("/submissions/{submission_id}/review")
def review(
    submission_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    sub = db.get(Submission, submission_id)
    if not sub:
        raise HTTPException(status_code=404, detail="Submission not found")
    listing = sub.listing
    if not listing or listing.sponsor_id != user.id:
        raise HTTPException(status_code=403, detail="Only the listing sponsor can review submissions")
    if listing.status != "open":
        raise HTTPException(status_code=400, detail="This listing is closed")
    if sub.status != "pending":
        raise HTTPException(status_code=400, detail="This submission was already reviewed")

    accept = bool(payload.get("accept"))
    try:
        review_submission(db, sub, accept)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    db.commit()
    return {"submission": sub.public()}

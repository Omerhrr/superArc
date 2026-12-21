"""Insights module: platform-wide leaderboard, stats and activity feed."""
from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from core.db import get_db
from modules.accounts.models import User
from modules.escrow.models import EscrowTx
from modules.listings.models import Listing, Activity
from modules.submissions.models import Submission

router = APIRouter(tags=["insights"])


@router.get("/leaderboard")
def leaderboard(db: Session = Depends(get_db)):
    members = db.query(User).filter(User.role == "member").all()
    rows = []
    for u in members:
        wins = (
            db.query(Submission)
            .filter(Submission.user_id == u.id, Submission.status == "accepted")
            .all()
        )
        earned = 0
        for w in wins:
            l = w.listing
            if l:
                earned += l.reward_usdc // max(1, l.winner_count)
        if earned > 0:
            d = u.public()
            d["wins"] = len(wins)
            d["earned_usdc"] = earned
            rows.append(d)
    rows.sort(key=lambda r: (-r["earned_usdc"], -r["wins"]))
    return {"leaderboard": rows}


@router.get("/stats")
def stats(db: Session = Depends(get_db)):
    total_earned = (
        db.query(func.coalesce(func.sum(EscrowTx.amount_usdc), 0))
        .filter(EscrowTx.kind == "release")
        .scalar()
    ) or 0
    listings_count = db.query(Listing).count()
    open_listings = db.query(Listing).filter(Listing.status == "open").count()
    users_count = db.query(User).count()
    return {
        "total_earned_usdc": total_earned,
        "listings_count": listings_count,
        "open_listings": open_listings,
        "users_count": users_count,
    }


@router.get("/activity")
def activity(db: Session = Depends(get_db)):
    rows = db.query(Activity).order_by(Activity.created_at.desc()).limit(30).all()
    return {"activity": [a.public() for a in rows]}

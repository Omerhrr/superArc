"""Listings HTTP API."""
from datetime import timedelta

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from core.db import get_db
from core.security import get_current_user, get_optional_user
from core.utils import utcnow_naive
from modules.accounts.models import User
from modules.escrow.models import EscrowTx
from modules.listings.models import Listing, Activity
from modules.listings.service import create_listing, query_listings
from modules.submissions.models import Submission

router = APIRouter(tags=["listings"])


def _listing_dict(db: Session, listing: Listing) -> dict:
    d = listing.public()
    d["escrow_transactions"] = [
        tx.public()
        for tx in db.query(EscrowTx)
        .filter(EscrowTx.listing_id == listing.id)
        .order_by(EscrowTx.created_at.asc())
        .all()
    ]
    return d


@router.get("/listings")
def list_listings(
    type: str = "",
    category: str = "",
    search: str = "",
    status: str = "",
    sort: str = "newest",
    db: Session = Depends(get_db),
):
    listings = query_listings(db, type, category, search, status, sort)
    return {"listings": [l.public() for l in listings]}


@router.get("/listings/featured")
def featured_listings(db: Session = Depends(get_db)):
    listings = (
        db.query(Listing)
        .filter(Listing.status == "open")
        .order_by(Listing.is_featured.desc(), Listing.reward_usdc.desc())
        .limit(8)
        .all()
    )
    return {"listings": [l.public() for l in listings]}


@router.post("/listings", status_code=201)
def post_listing(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != "sponsor":
        raise HTTPException(status_code=403, detail="Only sponsor accounts can create listings")
    try:
        listing = create_listing(db, user, payload)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    db.commit()
    return {"listing": listing.public()}


@router.get("/listings/{listing_id}")
def get_listing(listing_id: int, db: Session = Depends(get_db)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    return {"listing": _listing_dict(db, listing)}


@router.get("/listings/{listing_id}/submissions")
def listing_submissions(listing_id: int, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    if user.role != "sponsor" or listing.sponsor_id != user.id:
        raise HTTPException(status_code=403, detail="Only the listing sponsor can review submissions")
    subs = (
        db.query(Submission)
        .filter(Submission.listing_id == listing_id)
        .order_by(Submission.submitted_at.asc())
        .all()
    )
    return {"submissions": [s.public() for s in subs]}


@router.post("/listings/{listing_id}/submit", status_code=201)
def submit_to_listing(
    listing_id: int,
    payload: dict,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    listing = db.get(Listing, listing_id)
    if not listing:
        raise HTTPException(status_code=404, detail="Listing not found")
    if listing.status != "open":
        raise HTTPException(status_code=400, detail="This listing is no longer open")
    if listing.sponsor_id == user.id:
        raise HTTPException(status_code=400, detail="You cannot submit to your own listing")
    if listing.deadline and utcnow_naive() > listing.deadline:
        raise HTTPException(status_code=400, detail="The deadline for this listing has passed")

    existing = (
        db.query(Submission)
        .filter(Submission.listing_id == listing_id, Submission.user_id == user.id)
        .first()
    )
    if existing:
        raise HTTPException(status_code=400, detail="You already submitted to this listing")

    link = (payload.get("link") or "").strip()
    if not link.startswith("http"):
        raise HTTPException(status_code=400, detail="A valid submission link is required")

    sub = Submission(
        listing_id=listing_id,
        user_id=user.id,
        link=link,
        content=(payload.get("content") or "").strip(),
    )
    db.add(sub)
    db.add(Activity(
        kind="submission",
        message=f"@{user.username} submitted to '{listing.title[:60]}'",
        user_id=user.id,
        listing_id=listing.id,
    ))
    db.commit()
    return {"submission": sub.public()}

"""Listings service: creation with auto-escrow, querying and filters."""
from datetime import timedelta

from sqlalchemy import or_
from sqlalchemy.orm import Session

from core.utils import utcnow
from modules.accounts.models import User
from modules.listings.models import Listing, Activity
from modules.escrow.service import fund_escrow

VALID_TYPES = ("bounty", "project", "grant")


def create_listing(db: Session, sponsor: User, payload: dict) -> Listing:
    title = (payload.get("title") or "").strip()
    description = (payload.get("description") or "").strip()
    ltype = payload.get("type", "bounty")
    reward = payload.get("reward_usdc", 0)
    category = payload.get("category", "Other")

    if ltype not in VALID_TYPES:
        raise ValueError("type must be bounty, project or grant")
    if len(title) < 8:
        raise ValueError("Title must be at least 8 characters")
    if len(description) < 50:
        raise ValueError("Description must be at least 50 characters")
    if not isinstance(reward, int) or reward < 50:
        raise ValueError("reward_usdc must be an integer >= 50")
    if not category:
        raise ValueError("Category is required")

    deadline_days = payload.get("deadline_days") or 14
    listing = Listing(
        type=ltype,
        title=title,
        description=description,
        sponsor_id=sponsor.id,
        reward_usdc=reward,
        winner_count=max(1, min(int(payload.get("winner_count") or 1), 20)),
        category=category,
        skills=payload.get("skills") or [],
        deadline=utcnow().replace(tzinfo=None) + timedelta(days=int(deadline_days)),
        is_featured=reward >= 1000,
    )
    db.add(listing)
    db.flush()  # assign listing.id before escrow funding

    fund_escrow(db, listing, sponsor)
    db.add(Activity(
        kind="new_listing",
        message=f"New {ltype} '{title[:60]}' live with {reward:,} USDC funded on Arc",
        user_id=sponsor.id,
        listing_id=listing.id,
    ))
    return listing


def query_listings(
    db: Session,
    ltype: str = "",
    category: str = "",
    search: str = "",
    status: str = "",
    sort: str = "newest",
) -> list[Listing]:
    q = db.query(Listing)
    if ltype:
        q = q.filter(Listing.type == ltype)
    if category:
        q = q.filter(Listing.category == category)
    if status:
        q = q.filter(Listing.status == status)
    if search:
        like = f"%{search}%"
        q = q.filter(or_(Listing.title.ilike(like), Listing.description.ilike(like)))
    if sort == "reward":
        q = q.order_by(Listing.reward_usdc.desc())
    elif sort == "oldest":
        q = q.order_by(Listing.created_at.asc())
    else:
        q = q.order_by(Listing.created_at.desc())
    return q.limit(60).all()

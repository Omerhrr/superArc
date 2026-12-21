"""Accounts HTTP API: /auth/* (email + wallet login) and /users/*."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from core.db import get_db
from core.security import create_token, get_current_user, hash_password, verify_password
from modules.accounts.models import User
from modules.accounts.service import (
    wallet_nonce,
    wallet_verify,
    wallet_demo,
    x_start,
    x_verify,
    x_unlink,
)
from modules.escrow.models import EscrowTx
from modules.listings.models import Listing, Activity
from modules.submissions.models import Submission

router = APIRouter(tags=["accounts"])


def _token_for(user: User) -> dict:
    return {"token": create_token(user.id), "user": user.public()}


# ------------------------------------------------------------------ auth

@router.post("/auth/register", status_code=201)
def register(payload: dict, db: Session = Depends(get_db)):
    email = (payload.get("email") or "").strip().lower()
    username = (payload.get("username") or "").strip().lower()
    password = payload.get("password") or ""
    display_name = (payload.get("display_name") or username).strip()
    role = payload.get("role", "member")

    if "@" not in email or "." not in email.split("@")[-1]:
        raise HTTPException(status_code=400, detail="Enter a valid email address")
    if not username or not username.replace("_", "").isalnum():
        raise HTTPException(status_code=400, detail="Enter a valid username")
    if len(password) < 8:
        raise HTTPException(status_code=400, detail="Password must be at least 8 characters")
    if role not in ("member", "sponsor"):
        role = "member"
    if db.query(User).filter(func.lower(User.email) == email).first():
        raise HTTPException(status_code=400, detail="An account with this email already exists")
    if db.query(User).filter(User.username == username).first():
        raise HTTPException(status_code=400, detail="This username is taken")

    user = User(
        email=email,
        password_hash=hash_password(password),
        username=username,
        display_name=display_name,
        bio=payload.get("bio", ""),
        skills=payload.get("skills", []),
        role=role,
        org_name=payload.get("org_name") or None,
        wallet_address=(payload.get("wallet_address") or "").strip() or None,
    )
    db.add(user)
    db.commit()
    return _token_for(user)


@router.post("/auth/login")
def login(payload: dict, db: Session = Depends(get_db)):
    email = (payload.get("email") or "").strip().lower()
    password = payload.get("password") or ""
    user = db.query(User).filter(func.lower(User.email) == email).first()
    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    return _token_for(user)


@router.get("/auth/me")
def me(user: User = Depends(get_current_user)):
    return {"user": user.public()}


# ------------------------------------------------------------------ wallet auth

@router.post("/auth/wallet/nonce")
def wallet_nonce_route(payload: dict):
    return wallet_nonce((payload.get("address") or "").strip())


@router.post("/auth/wallet/verify")
def wallet_verify_route(payload: dict, db: Session = Depends(get_db)):
    return wallet_verify(
        db,
        (payload.get("address") or "").strip(),
        payload.get("signature") or "",
        payload.get("nonce") or "",
    )


@router.post("/auth/wallet/demo")
def wallet_demo_route(db: Session = Depends(get_db)):
    return wallet_demo(db)


# ------------------------------------------------------------------ users

def _user_stats(db: Session, user: User) -> dict:
    wins = (
        db.query(Submission)
        .filter(Submission.user_id == user.id, Submission.status == "accepted")
        .all()
    )
    submissions_count = db.query(Submission).filter(Submission.user_id == user.id).count()
    earned = 0
    win_rows = []
    for w in wins:
        listing = w.listing
        share = listing.reward_usdc // max(1, listing.winner_count)
        earned += share
        win_rows.append({
            "listing_id": listing.id,
            "title": listing.title,
            "placement": w.placement,
            "reward_usdc": share,
        })
    return {
        "earned_usdc": earned,
        "wins_count": len(wins),
        "submissions_count": submissions_count,
        "wins": win_rows,
    }


@router.get("/users/me/dashboard")
def sponsor_dashboard(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if user.role != "sponsor":
        raise HTTPException(status_code=403, detail="Only sponsor accounts have a dashboard")
    listings = (
        db.query(Listing).filter(Listing.sponsor_id == user.id).order_by(Listing.created_at.desc()).all()
    )
    out = []
    for l in listings:
        d = l.public()
        d["pending_submissions"] = (
            db.query(Submission)
            .filter(Submission.listing_id == l.id, Submission.status == "pending")
            .count()
        )
        out.append(d)
    spent = (
        db.query(func.coalesce(func.sum(EscrowTx.amount_usdc), 0))
        .join(Listing, Listing.id == EscrowTx.listing_id)
        .filter(Listing.sponsor_id == user.id, EscrowTx.kind == "release")
        .scalar()
    ) or 0
    return {"total_spent_usdc": spent, "listings": out}


@router.put("/users/me")
def update_me(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    for field in ("display_name", "bio", "x_username", "wallet_address", "org_name"):
        if field in payload:
            value = (payload.get(field) or "").strip() or None
            if field == "display_name" and not value:
                raise HTTPException(status_code=400, detail="Display name cannot be empty")
            if field == "x_username" and value:
                value = value.lstrip("@")
            setattr(user, field, value)
    if "skills" in payload and isinstance(payload["skills"], list):
        user.skills = [s.strip() for s in payload["skills"] if isinstance(s, str) and s.strip()][:12]
    db.commit()
    return {"user": user.public()}


@router.get("/users/{username}")
def get_user(username: str, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    profile = db.query(User).filter(User.username == username).first()
    if not profile:
        raise HTTPException(status_code=404, detail="User not found")
    d = profile.public()
    d.update(_user_stats(db, profile))
    if user.id == profile.id:
        subs = (
            db.query(Submission)
            .filter(Submission.user_id == profile.id)
            .order_by(Submission.submitted_at.desc())
            .all()
        )
        d["my_submissions"] = [
            {
                "id": s.id,
                "listing_id": s.listing_id,
                "listing_title": s.listing.title if s.listing else "",
                "status": s.status,
                "submitted_at": s.submitted_at.isoformat(),
            }
            for s in subs
        ]
    return {"user": d}


# ------------------------------------------------------------------ X verification

@router.post("/users/me/x/start")
def x_start_route(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return x_start(db, user, payload.get("x_username") or "")


@router.post("/users/me/x/verify")
def x_verify_route(payload: dict, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return x_verify(db, user, payload.get("profile_url") or "")


@router.post("/users/me/x/unlink")
def x_unlink_route(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    return x_unlink(db, user)

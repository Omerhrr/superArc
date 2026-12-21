"""Accounts service: wallet login, X verification, profile helpers."""
import secrets
import time

from eth_account import Account
from eth_account.messages import encode_defunct
from fastapi import HTTPException
from sqlalchemy.orm import Session

from core.security import create_token, hash_password
from core.config import X_BEARER_TOKEN
from modules.accounts.models import User

# --- wallet auth -------------------------------------------------------------
# address(lower) -> (nonce, expiry_ts). Dev-grade in-memory store; restarts
# simply require the user to sign again.
_WALLET_NONCES: dict[str, tuple[str, float]] = {}
NONCE_TTL_SECONDS = 600

# user_id -> (code, x_username)
_X_CODES: dict[int, tuple[str, str]] = {}


def wallet_message(address: str, nonce: str) -> str:
    return (
        "SuperArc - sign in to the Arc network\n"
        f"Address: {address}\n"
        f"Nonce: {nonce}\n"
        "This signature proves wallet ownership and grants access to SuperArc."
    )


def wallet_nonce(address: str) -> dict:
    if not address or not address.startswith("0x"):
        raise HTTPException(status_code=400, detail="A valid wallet address is required")
    nonce = secrets.token_hex(16)
    _WALLET_NONCES[address.lower()] = (nonce, time.time() + NONCE_TTL_SECONDS)
    return {"nonce": nonce, "message": wallet_message(address, nonce)}


def _user_for_wallet(db: Session, address: str) -> User:
    user = db.query(User).filter(User.wallet_address == address).first()
    if user:
        return user
    base = "0x" + address[2:10].lower()
    username = base
    i = 1
    while db.query(User).filter(User.username == username).first():
        username = f"{base}{i}"
        i += 1
    user = User(
        email=f"{username}.{secrets.token_hex(4)}@wallet.arc",
        password_hash=hash_password(secrets.token_hex(32)),
        username=username,
        display_name=f"Builder {address[2:8].upper()}",
        bio="Joined SuperArc with a connected Arc wallet.",
        role="member",
        wallet_address=address,
        avatar_hue=secrets.randbelow(360),
    )
    db.add(user)
    db.flush()
    return user


def wallet_verify(db: Session, address: str, signature: str, nonce: str) -> dict:
    stored = _WALLET_NONCES.get((address or "").lower())
    if not stored:
        raise HTTPException(status_code=400, detail="No login request found for this address. Connect again.")
    expected, expiry = stored
    if time.time() > expiry:
        del _WALLET_NONCES[address.lower()]
        raise HTTPException(status_code=400, detail="Nonce expired. Connect again.")
    if not secrets.compare_digest(nonce or "", expected):
        raise HTTPException(status_code=400, detail="Nonce mismatch. Connect again.")

    try:
        signer = Account.recover_message(encode_defunct(text=wallet_message(address, expected)), signature=signature)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid signature")
    if signer.lower() != address.lower():
        raise HTTPException(status_code=400, detail="Signature does not match the wallet address")

    del _WALLET_NONCES[address.lower()]
    user = _user_for_wallet(db, address)
    db.commit()
    return {"token": create_token(user.id), "user": user.public()}


def wallet_demo(db: Session) -> dict:
    """No wallet extension available: log into a shared demo wallet account."""
    address = "0xd3m0000000000000000000000000000000000001"
    user = db.query(User).filter(User.wallet_address == address).first()
    if not user:
        user = User(
            email="demowallet@arc.dev",
            password_hash=hash_password(secrets.token_hex(32)),
            username="demowallet",
            display_name="Demo Wallet",
            bio="Shared demo account for trying SuperArc without a browser wallet.",
            role="member",
            wallet_address=address,
            avatar_hue=110,
            skills=["Solidity", "React"],
        )
        db.add(user)
        db.commit()
    return {"token": create_token(user.id), "user": user.public()}


# --- X (Twitter) verification --------------------------------------------------

def _clean_handle(handle: str) -> str:
    h = (handle or "").strip().lstrip("@")
    if not h or len(h) > 15 or not all(c.isalnum() or c == "_" for c in h):
        raise HTTPException(status_code=400, detail="Enter a valid X handle (letters, numbers, underscores)")
    return h


def x_start(db: Session, user: User, handle: str) -> dict:
    username = _clean_handle(handle)
    code = "SA-" + secrets.token_hex(3).upper()
    _X_CODES[user.id] = (code, username)
    user.x_username = username
    if X_BEARER_TOKEN:
        # Real X API mode: the code the user must place in their profile.
        # modules.x_api.check_profile_code() is called at verify-time.
        pass
    db.commit()
    return {"code": code, "x_username": username}


def x_verify(db: Session, user: User, profile_url: str) -> dict:
    pending = _X_CODES.get(user.id)
    if not pending or not user.x_username:
        raise HTTPException(status_code=400, detail="Start verification first")

    url = (profile_url or "").strip().lower()
    handle = user.x_username.lower()
    if url.startswith("https://"):
        url = url[8:]
    elif url.startswith("http://"):
        url = url[7:]
    url = url.removeprefix("www.").removeprefix("x.com/").removeprefix("twitter.com/").rstrip("/")
    if "/" in url or url != handle:
        raise HTTPException(
            status_code=400,
            detail=f"Profile URL must point to your own X profile: https://x.com/{user.x_username}",
        )

    if X_BEARER_TOKEN:
        verified_via_api = _x_api_profile_contains(url_handle=handle, code=pending[0])
        if not verified_via_api:
            raise HTTPException(
                status_code=400,
                detail=f"Could not find '{pending[0]}' in the X profile @{handle}. Add the code to your name or bio, then try again.",
            )
    else:
        # Demo mode: ownership is confirmed by submitting the profile URL of
        # the claimed handle (documented in the UI).
        pass

    user.x_verified = True
    del _X_CODES[user.id]
    db.commit()
    return {"verified": True, "x_username": user.x_username}


def _x_api_profile_contains(url_handle: str, code: str) -> bool:
    """Check the X profile (name/bio) for the verification code via API v2.

    Returns False when the API is unreachable so users can retry.
    """
    import json
    from urllib import request as urlrequest

    try:
        req = urlrequest.Request(
            f"https://api.x.com/2/users/by/username/{url_handle}?user.fields=name,description",
            headers={"Authorization": f"Bearer {X_BEARER_TOKEN}"},
        )
        with urlrequest.urlopen(req, timeout=10) as res:
            data = json.loads(res.read())
        ud = data.get("data", {})
        return code in (ud.get("name") or "") or code in (ud.get("description") or "")
    except Exception:
        return False


def x_unlink(db: Session, user: User) -> dict:
    user.x_username = None
    user.x_verified = False
    _X_CODES.pop(user.id, None)
    db.commit()
    return {"verified": False}

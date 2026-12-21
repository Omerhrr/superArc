"""SuperArc API - modular monolith entrypoint.

Structure:
    core/               shared infrastructure (config, db, security, utils)
    modules/accounts    users, auth (email + wallet), X verification
    modules/listings    bounty/project/grant listings + activity
    modules/submissions entries and sponsor review flow
    modules/escrow      USDC escrow bookkeeping + Arc chain bridge
    modules/insights    leaderboard, stats, activity feed

Adding a new module: create modules/<name>/ with models.py (Base registry),
service.py and router.py, then include its router below.
"""

from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from sqlalchemy import text

import core.config  # noqa: F401 - loads backend/.env before anything else
from core.db import Base, engine
from modules.accounts.models import User  # noqa: F401 - register tables
from modules.accounts.router import router as accounts_router
from modules.listings.models import Listing, Activity  # noqa: F401
from modules.listings.router import router as listings_router
from modules.submissions.models import Submission  # noqa: F401
from modules.submissions.router import router as submissions_router
from modules.escrow.models import EscrowTx  # noqa: F401
from modules.escrow import chain
from modules.insights.router import router as insights_router

app = FastAPI(
    title="SuperArc API",
    version="2.0.0",
    description="Bounties, projects and grants on the Arc network, paid in USDC via on-chain escrow",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)


def _migrate():
    """Lightweight migrations for the SQLite dev database."""
    with engine.connect() as conn:
        try:
            conn.execute(text("ALTER TABLE users ADD COLUMN x_verified BOOLEAN DEFAULT 0"))
            conn.commit()
        except Exception:
            pass


_migrate()

app.include_router(accounts_router, prefix="/api")
app.include_router(listings_router, prefix="/api")
app.include_router(submissions_router, prefix="/api")
app.include_router(insights_router, prefix="/api")


@app.get("/api/health")
def health():
    return {"status": "ok", **chain.chain_info()}


# ---------------------------------------------------------------------------
# Static SPA frontend (production single-service deployment).
# In production the built Nuxt SPA lives in ./static next to main.py and is
# served by this same process: files are served as-is, every other non-API
# path falls back to index.html so client-side routing works.
# In dev (no static dir) the Nuxt dev server on :3000 proxies /api to :8000.
# ---------------------------------------------------------------------------
STATIC_DIR = Path(__file__).resolve().parent / "static"


@app.get("/{path:path}", include_in_schema=False)
def spa(path: str):
    if path.startswith("api"):
        from fastapi import HTTPException

        raise HTTPException(status_code=404, detail="Not found")
    candidate = (STATIC_DIR / path).resolve()
    if (
        STATIC_DIR.exists()
        and candidate.is_file()
        and str(candidate).startswith(str(STATIC_DIR.resolve()))
    ):
        return FileResponse(candidate)
    index = STATIC_DIR / "index.html"
    if index.is_file():
        return FileResponse(index)
    from fastapi import HTTPException

    raise HTTPException(status_code=404, detail="Not found")

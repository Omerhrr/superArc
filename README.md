# SuperArc

**Bounties, projects and grants on the Arc network - paid in USDC via on-chain escrow.**

SuperArc is a full-featured clone (and more) of earn.superteam.fun, rebuilt for **Arc**, Circle's USDC-native L1 (chain ID `5042002`). Sponsors post USDC-funded opportunities that are locked in escrow the moment they go live; members submit work, sponsors pick winners, and escrow releases payouts straight to winner wallets with sub-second settlement and dollar-denominated fees.

## Features

- **Bounties, projects & grants** - one platform for short-term contests, longer engagements and funding programs
- **USDC escrow on Arc** - funds locked on listing creation, released to winners on-chain (real signed transactions against the deployed `SuperArcEscrow` contract), with transparent simulation fallback in dev
- **Wallet login** - connect MetaMask/Rabby, sign a `personal_sign` nonce message, and the backend recovers the signer to authenticate (no password needed)
- **Email/password accounts** too, with sponsor and member roles
- **Sponsor dashboard** - create listings, review submissions, pick winners, track escrow state per listing
- **Leaderboard & live activity feed** - top earners ranked by USDC won from Arc escrow
- **X (Twitter) verification** - SA-XXXXXX profile-code flow with optional real X API v2 integration (set `X_BEARER_TOKEN`)

## Tech stack

| Layer      | Tech |
|------------|------|
| Backend    | FastAPI + SQLAlchemy (SQLite dev DB), JWT auth, PBKDF2 hashing |
| Frontend   | Nuxt 3 + TailwindCSS (Superteam-style dark UI: near-black + lime `#BFFF3C`) |
| Contracts  | Foundry / Solidity 0.8.24 - `SuperArcEscrow` + `MockUSDC` (6 decimals) |
| Chain      | Arc simulation via anvil (chainId 5042002); one-line switch to Arc testnet |

## Architecture (modular monolith)

The backend is deliberately organized as a **modular monolith**: one deployable app, strictly separated modules with their own models / service / router, sharing only `core/` infrastructure. New modules can be added without touching existing ones.

```
backend/
├── main.py                  # app entrypoint, wires module routers
├── core/                    # shared infrastructure
│   ├── config.py            # env settings (.env loader, chain network selection)
│   ├── db.py                # engine, session, shared DeclarativeBase
│   ├── security.py          # password hashing, JWT, request guards
│   └── utils.py             # shared helpers
└── modules/
    ├── accounts/            # users, auth (email + wallet), X verification
    │   ├── models.py  service.py  router.py
    ├── listings/            # bounty/project/grant listings + activity feed
    │   ├── models.py  service.py  router.py
    ├── submissions/         # entries + sponsor review flow (pick winner)
    │   ├── models.py  service.py  router.py
    ├── escrow/              # escrow bookkeeping + Arc chain bridge
    │   ├── models.py  chain.py  service.py
    └── insights/            # leaderboard, platform stats
        └── router.py
```

**Adding a module**: create `modules/<name>/` with `models.py` (registers tables on the shared `Base`), `service.py` and `router.py`, then include the router in `main.py`.

### Escrow flow

1. Sponsor publishes a listing -> escrow `fund(listingId, amount)` is called on-chain (USDC, 6 decimals) -> `escrow_status = funded`
2. Member submits work before the deadline
3. Sponsor picks a winner -> `release(listingId, winnerWallet, amount)` on-chain -> winner wallet receives USDC, listing completes

If the chain is unreachable, the same flow runs in simulated mode with identical transaction bookkeeping, so development never blocks.

## Getting started

### Contracts (Arc sim chain)

```bash
cd contracts
anvil --chain-id 5042002        # terminal 1 - local Arc simulation
forge install                   # first run only
forge test                      # 5 tests pass
forge script script/Deploy.s.sol --rpc-url http://127.0.0.1:8545 --broadcast
```

### Backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install fastapi uvicorn sqlalchemy pyjwt eth-account eth-abi eth-utils
cp .env.example .env            # set ESCROW_ADDRESS / USDC_ADDRESS / SERVICE_KEY from the deploy
python seed.py                  # Arc-ecosystem demo data (15 users, 18 listings)
uvicorn main:app --port 8000 --reload
```

Demo accounts (password `password123`): sponsor `circle@arc.dev`, member `maya@builder.dev`.

### Frontend

```bash
cd frontend
npm install
npm run dev                     # http://localhost:3000 (proxies /api -> :8000)
```

## Switching to the real Arc testnet

In `backend/.env`:

```
CHAIN_NETWORK=testnet
ARC_TESTNET_RPC=<Arc testnet RPC endpoint>
```

No code changes required - the chain bridge reads everything from config.

## API overview

`GET /api/health` · `POST /api/auth/register|login|wallet/nonce|wallet/verify|wallet/demo` ·
`GET /api/listings` (+`type/category/search/sort/status` filters) · `POST /api/listings` ·
`GET /api/listings/{id}` · `POST /api/listings/{id}/submit` · `POST /api/submissions/{id}/review` ·
`GET /api/leaderboard|stats|activity` · `GET /api/users/{username}` · `PUT /api/users/me` ·
`POST /api/users/me/x/start|verify|unlink`

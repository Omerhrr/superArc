"""Central application configuration.

Every module reads settings from here instead of touching os.environ
directly, so deployment-specific wiring stays in one place.
"""
import os
from pathlib import Path


def _load_dotenv() -> None:
    env_file = Path(__file__).resolve().parent.parent / ".env"
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


_load_dotenv()

SECRET_KEY = os.environ.get("SECRET_KEY", "superarc-dev-secret-change-me")
_raw_db_url = os.environ.get("DATABASE_URL", "sqlite:///./superarc.db")
# Ignore foreign DATABASE_URL values injected by the host environment;
# only accept URLs SQLAlchemy can actually handle.
DATABASE_URL = _raw_db_url if "://" in _raw_db_url and not _raw_db_url.startswith("file:") else "sqlite:///./superarc.db"

# --- chain network selection -----------------------------------------------
# sim     : local anvil chain simulating Arc (deployed escrow contract)
# testnet : Circle's Arc testnet RPC (requires a funded testnet key)
CHAIN_NETWORK = os.environ.get("CHAIN_NETWORK", "sim")
ARC_TESTNET_RPC = os.environ.get("ARC_TESTNET_RPC", "")
CHAIN_SIM_RPC = os.environ.get("RPC_URL", "http://127.0.0.1:8545")
CHAIN_ID_SIM = int(os.environ.get("CHAIN_ID", "5042002"))
CHAIN_ID_TESTNET = int(os.environ.get("CHAIN_ID_TESTNET", "5042002"))

ESCROW_ADDRESS = os.environ.get("ESCROW_ADDRESS", "")
USDC_ADDRESS = os.environ.get("USDC_ADDRESS", "")
SERVICE_KEY = os.environ.get("SERVICE_KEY", "")

# --- X (Twitter) verification ----------------------------------------------
# When an X API v2 bearer token is configured, verification checks the user's
# profile (name/bio) for the verification code. Without a token it falls back
# to demo mode (code + profile URL ownership confirmation).
X_BEARER_TOKEN = os.environ.get("X_BEARER_TOKEN", "")

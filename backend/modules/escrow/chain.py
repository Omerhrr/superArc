"""Arc chain bridge (escrow module).

Sends real, signed transactions to an EVM chain that runs the deployed
SuperArcEscrow contract. In the default `sim` network mode this is a local
anvil chain (chainId 5042002 = Arc testnet chain id). Switching to the real
Arc testnet is a one-line change in backend/.env:

    CHAIN_NETWORK=testnet
    ARC_TESTNET_RPC=https://rpc.testnet.arc.network

The service key funds escrow on behalf of sponsors and releases payouts to
winner wallets. When the chain is unreachable the rest of the app transparently
falls back to simulated escrow with the same bookkeeping.
"""

import json
import time
from urllib import request as urlrequest

from eth_account import Account
from eth_abi import encode as abi_encode
from eth_utils import keccak

from core.config import (
    CHAIN_NETWORK,
    CHAIN_SIM_RPC,
    CHAIN_ID_SIM,
    CHAIN_ID_TESTNET,
    ARC_TESTNET_RPC,
    ESCROW_ADDRESS,
    USDC_ADDRESS,
    SERVICE_KEY,
)


def rpc_url() -> str:
    if CHAIN_NETWORK == "testnet" and ARC_TESTNET_RPC:
        return ARC_TESTNET_RPC
    return CHAIN_SIM_RPC


def chain_id() -> int:
    return CHAIN_ID_TESTNET if CHAIN_NETWORK == "testnet" else CHAIN_ID_SIM


_account = Account.from_key(SERVICE_KEY) if SERVICE_KEY else None


def _rpc(method: str, params: list):
    body = json.dumps({"jsonrpc": "2.0", "method": method, "params": params, "id": 1}).encode()
    req = urlrequest.Request(rpc_url(), data=body, headers={"Content-Type": "application/json"})
    with urlrequest.urlopen(req, timeout=10) as res:
        out = json.loads(res.read())
    if "error" in out:
        raise RuntimeError(f"RPC error: {out['error']}")
    return out["result"]


def chain_ready() -> bool:
    if not _account or not ESCROW_ADDRESS:
        return False
    try:
        _rpc("eth_chainId", [])
        return True
    except Exception:
        return False


def chain_info() -> dict:
    ready = chain_ready()
    return {
        "chain_mode": "arc-testnet" if ready and CHAIN_NETWORK == "testnet" else ("arc-sim" if ready else "simulated"),
        "rpc_url": rpc_url(),
        "chain_id": chain_id(),
        "gas_token": "USDC",
        "escrow_contract": ESCROW_ADDRESS,
        "usdc_contract": USDC_ADDRESS,
        "service_address": _account.address if _account else None,
    }


def _selector(sig: str) -> bytes:
    return keccak(text=sig)[:4]


def _send_tx(to: str, data: bytes) -> str:
    nonce = int(_rpc("eth_getTransactionCount", [_account.address, "pending"]), 16)
    gas_price = int(_rpc("eth_gasPrice", []), 16)
    tx = {
        "to": to,
        "data": "0x" + data.hex(),
        "nonce": nonce,
        "gas": 400_000,
        "gasPrice": gas_price,
        "chainId": chain_id(),
    }
    signed = Account.sign_transaction(tx, SERVICE_KEY)
    raw = signed.raw_transaction if hasattr(signed, "raw_transaction") else signed.rawTransaction
    tx_hash = _rpc("eth_sendRawTransaction", ["0x" + raw.hex()])
    # wait for the receipt (max ~15s)
    for _ in range(30):
        receipt = _rpc("eth_getTransactionReceipt", [tx_hash])
        if receipt is not None:
            if int(receipt["status"], 16) != 1:
                raise RuntimeError("transaction reverted")
            return receipt["transactionHash"]
        time.sleep(0.5)
    return tx_hash


def chain_fund(listing_id: int, amount_usdc: int) -> dict:
    """Lock amount in escrow on-chain. Returns tx info."""
    data = _selector("fund(uint256,uint256)") + abi_encode(
        ["uint256", "uint256"], [listing_id, amount_usdc * 10**6]
    )
    tx_hash = _send_tx(ESCROW_ADDRESS, data)
    return {
        "tx_hash": tx_hash,
        "from_address": _account.address,
        "to_address": ESCROW_ADDRESS,
    }


def chain_release(listing_id: int, winner_address: str, amount_usdc: int) -> dict:
    """Release the payout to a winner wallet on-chain. Returns tx info."""
    data = _selector("release(uint256,address,uint256)") + abi_encode(
        ["uint256", "address", "uint256"], [listing_id, winner_address, amount_usdc * 10**6]
    )
    tx_hash = _send_tx(ESCROW_ADDRESS, data)
    return {
        "tx_hash": tx_hash,
        "from_address": ESCROW_ADDRESS,
        "to_address": winner_address,
    }

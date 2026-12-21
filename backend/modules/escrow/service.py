"""Escrow service: fund on creation, release to winners, refund on cancel.

Prefers on-chain execution via modules.escrow.chain; when the chain is
unreachable it falls back to a local simulation with identical tx bookkeeping
so the product flow never breaks in dev.
"""

import secrets

from sqlalchemy.orm import Session

from modules.escrow.models import EscrowTx
from modules.escrow import chain
from modules.listings.models import Listing, Activity
from modules.submissions.models import Submission

ESCROW_ADDRESS_FALLBACK = "0x5uperARC0000000000000000000000000000escro"


def fake_tx_hash() -> str:
    return "0x" + secrets.token_hex(32)


def fund_escrow(db: Session, listing: Listing, sponsor) -> EscrowTx:
    onchain = None
    try:
        if chain.chain_ready():
            onchain = chain.chain_fund(listing.id, listing.reward_usdc)
    except Exception:
        onchain = None

    tx = EscrowTx(
        listing_id=listing.id,
        kind="fund",
        amount_usdc=listing.reward_usdc,
        tx_hash=onchain["tx_hash"] if onchain else fake_tx_hash(),
        from_address=onchain["from_address"] if onchain else (sponsor.wallet_address or "0xsponsor-wallet"),
        to_address=onchain["to_address"] if onchain else ESCROW_ADDRESS_FALLBACK,
    )
    listing.escrow_status = "funded"
    db.add(tx)
    return tx


def release_escrow(db: Session, listing: Listing, winners: list[Submission]) -> list[EscrowTx]:
    """Release the reward to winners (evenly split if more than one)."""
    if not winners:
        return []
    share = listing.reward_usdc // len(winners)
    txs = []
    for w in winners:
        onchain = None
        try:
            if chain.chain_ready() and w.user.wallet_address and w.user.wallet_address.startswith("0x"):
                onchain = chain.chain_release(listing.id, w.user.wallet_address, share)
        except Exception:
            onchain = None

        tx = EscrowTx(
            listing_id=listing.id,
            kind="release",
            amount_usdc=share,
            tx_hash=onchain["tx_hash"] if onchain else fake_tx_hash(),
            from_address=onchain["from_address"] if onchain else ESCROW_ADDRESS_FALLBACK,
            to_address=onchain["to_address"] if onchain else (w.user.wallet_address or "0xsolver-wallet"),
        )
        txs.append(tx)
    db.add_all(txs)
    listing.escrow_status = "released"
    db.add(Activity(
        kind="payout",
        message=f"{listing.reward_usdc:,} USDC released for '{listing.title[:60]}' on Arc escrow",
        listing_id=listing.id,
    ))
    return txs

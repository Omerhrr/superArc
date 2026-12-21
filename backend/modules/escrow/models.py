"""Escrow module models: on-chain transaction bookkeeping."""
from datetime import datetime

from sqlalchemy import String, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from core.utils import utcnow


class EscrowTx(Base):
    __tablename__ = "escrow_transactions"

    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listings.id"), index=True)
    kind: Mapped[str] = mapped_column(String(16))  # fund | release | refund
    amount_usdc: Mapped[int] = mapped_column(Integer)
    tx_hash: Mapped[str] = mapped_column(String(80))
    from_address: Mapped[str] = mapped_column(String(64), default="")
    to_address: Mapped[str] = mapped_column(String(64), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    listing = relationship("Listing", back_populates="transactions")

    def public(self) -> dict:
        return {
            "id": self.id,
            "listing_id": self.listing_id,
            "kind": self.kind,
            "amount_usdc": self.amount_usdc,
            "tx_hash": self.tx_hash,
            "from_address": self.from_address,
            "to_address": self.to_address,
            "created_at": self.created_at.isoformat(),
        }

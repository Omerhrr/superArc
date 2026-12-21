"""Listings module models: bounty/project/grant listings + activity feed."""
from datetime import datetime

from sqlalchemy import String, Text, Integer, DateTime, ForeignKey, Boolean, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from core.utils import utcnow


class Listing(Base):
    __tablename__ = "listings"

    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[str] = mapped_column(String(16), index=True)  # bounty | project | grant
    title: Mapped[str] = mapped_column(String(255))
    description: Mapped[str] = mapped_column(Text)
    sponsor_id: Mapped[int] = mapped_column(ForeignKey("users.id"))
    reward_usdc: Mapped[int] = mapped_column(Integer)
    winner_count: Mapped[int] = mapped_column(Integer, default=1)
    category: Mapped[str] = mapped_column(String(32), index=True)  # Design | Development | Content | Other
    skills: Mapped[list] = mapped_column(JSON, default=list)
    status: Mapped[str] = mapped_column(String(16), default="open", index=True)  # open | completed | cancelled
    deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    is_featured: Mapped[bool] = mapped_column(Boolean, default=False)
    escrow_status: Mapped[str] = mapped_column(String(16), default="unfunded")  # unfunded | funded | released
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    sponsor = relationship("User")
    submissions = relationship("Submission", back_populates="listing")
    transactions = relationship("EscrowTx", back_populates="listing", cascade="all, delete-orphan")

    def public(self, include_submissions_count: bool = True) -> dict:
        d = {
            "id": self.id,
            "type": self.type,
            "title": self.title,
            "description": self.description,
            "reward_usdc": self.reward_usdc,
            "winner_count": self.winner_count,
            "category": self.category,
            "skills": self.skills or [],
            "status": self.status,
            "deadline": self.deadline.isoformat() if self.deadline else None,
            "is_featured": self.is_featured,
            "escrow_status": self.escrow_status,
            "created_at": self.created_at.isoformat(),
            "sponsor": self.sponsor.public() if self.sponsor else None,
        }
        if include_submissions_count:
            d["submissions_count"] = len(self.submissions)
        return d


class Activity(Base):
    __tablename__ = "activities"

    id: Mapped[int] = mapped_column(primary_key=True)
    kind: Mapped[str] = mapped_column(String(32))  # submission | winner | new_listing | payout
    message: Mapped[str] = mapped_column(String(300))
    user_id: Mapped[int | None] = mapped_column(ForeignKey("users.id"), nullable=True)
    listing_id: Mapped[int | None] = mapped_column(ForeignKey("listings.id"), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    def public(self) -> dict:
        return {
            "id": self.id,
            "kind": self.kind,
            "message": self.message,
            "user_id": self.user_id,
            "listing_id": self.listing_id,
            "created_at": self.created_at.isoformat(),
        }

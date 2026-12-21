"""Submissions module models: entries members submit to listings."""
from datetime import datetime

from sqlalchemy import String, Text, Integer, DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from core.utils import utcnow


class Submission(Base):
    __tablename__ = "submissions"

    id: Mapped[int] = mapped_column(primary_key=True)
    listing_id: Mapped[int] = mapped_column(ForeignKey("listings.id"), index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True)
    link: Mapped[str] = mapped_column(String(512), default="")
    content: Mapped[str] = mapped_column(Text, default="")
    status: Mapped[str] = mapped_column(String(16), default="pending")  # pending | rejected | accepted
    placement: Mapped[int | None] = mapped_column(Integer, nullable=True)  # 1..n winner rank
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    listing = relationship("Listing", back_populates="submissions")
    user = relationship("User")

    def public(self) -> dict:
        return {
            "id": self.id,
            "listing_id": self.listing_id,
            "user": self.user.public() if self.user else None,
            "link": self.link,
            "content": self.content,
            "status": self.status,
            "placement": self.placement,
            "submitted_at": self.submitted_at.isoformat(),
        }

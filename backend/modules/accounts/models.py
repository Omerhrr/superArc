"""Accounts module: users, auth (email/wallet), profiles, X verification."""
from datetime import datetime

from sqlalchemy import String, Text, Integer, Boolean, JSON, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from core.db import Base
from core.utils import utcnow


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(255))
    username: Mapped[str] = mapped_column(String(64), unique=True, index=True)
    display_name: Mapped[str] = mapped_column(String(128))
    bio: Mapped[str] = mapped_column(Text, default="")
    skills: Mapped[list] = mapped_column(JSON, default=list)
    role: Mapped[str] = mapped_column(String(16), default="member")  # member | sponsor
    avatar_hue: Mapped[int] = mapped_column(Integer, default=120)
    x_username: Mapped[str | None] = mapped_column(String(64), nullable=True)
    x_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    wallet_address: Mapped[str | None] = mapped_column(String(64), nullable=True)
    org_name: Mapped[str | None] = mapped_column(String(128), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    def public(self) -> dict:
        return {
            "id": self.id,
            "username": self.username,
            "display_name": self.display_name,
            "bio": self.bio,
            "skills": self.skills or [],
            "role": self.role,
            "avatar_hue": self.avatar_hue,
            "x_username": self.x_username,
            "x_verified": self.x_verified,
            "wallet_address": self.wallet_address,
            "org_name": self.org_name,
            "created_at": self.created_at.isoformat(),
        }

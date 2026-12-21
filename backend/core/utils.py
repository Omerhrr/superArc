"""Shared small utilities used across modules."""
from datetime import datetime, timezone


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def utcnow_naive() -> datetime:
    """SQLite stores naive datetimes - use this for comparisons with DB values."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

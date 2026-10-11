"""Shared utilities."""
from datetime import datetime, timezone


def utc_now() -> datetime:
    """Return current UTC time as a naive datetime (for DB compatibility)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

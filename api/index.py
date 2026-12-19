"""Vercel serverless entrypoint for ParkSaathi Nagpur."""

from __future__ import annotations

from app.db import SessionLocal, init_db
from app.main import app
from app.models import Lane

# Ensure SQLite schema and placeholder seed exist in /tmp on every cold start
# (even if the serverless runtime skips ASGI lifespan hooks).
init_db()
with SessionLocal() as _db:
    if _db.query(Lane.id).first() is None:
        from seed import seed

        seed()

__all__ = ["app"]

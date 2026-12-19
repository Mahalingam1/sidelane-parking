"""SQLAlchemy ORM models for ParkSaathi Nagpur."""

from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import (
    Boolean,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db import Base


def utcnow() -> datetime:
    """Return current UTC time as a naive datetime (consistent with SQLite storage)."""
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Lane(Base):
    __tablename__ = "lanes"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(160), unique=True, nullable=False, index=True)
    area: Mapped[str] = mapped_column(String(60), nullable=False, index=True)
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lng: Mapped[float] = mapped_column(Float, nullable=False)
    capacity: Mapped[int] = mapped_column(Integer, nullable=False, default=10)
    current_free: Mapped[int] = mapped_column(Integer, nullable=False, default=5)
    # One of: FREE, LIKELY_FREE, FULL, UNKNOWN
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="LIKELY_FREE")
    last_updated: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)
    verified: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    notes: Mapped[str] = mapped_column(Text, nullable=False, default="")

    reports: Mapped[list[Report]] = relationship(back_populates="lane", cascade="all, delete-orphan")


class Landmark(Base):
    __tablename__ = "landmarks"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(160), unique=True, nullable=False, index=True)
    aliases: Mapped[list[str]] = mapped_column(JSON, nullable=False, default=list)
    area: Mapped[str] = mapped_column(String(60), nullable=False, default="")
    lat: Mapped[float] = mapped_column(Float, nullable=False)
    lng: Mapped[float] = mapped_column(Float, nullable=False)


class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    lane_id: Mapped[int] = mapped_column(ForeignKey("lanes.id"), nullable=False, index=True)
    user_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    # One of: PARKED, FULL
    outcome: Mapped[str] = mapped_column(String(16), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, index=True)
    is_simulated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    lane: Mapped[Lane] = relationship(back_populates="reports")


class RequestLog(Base):
    __tablename__ = "request_logs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    # One of: en, hi, mr
    language: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    # One of: location, text, voice
    input_type: Mapped[str] = mapped_column(String(16), nullable=False, default="text")
    area: Mapped[str | None] = mapped_column(String(60), nullable=True, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow, index=True)
    resulted_in_suggestion: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    suggested_lane_id: Mapped[int | None] = mapped_column(ForeignKey("lanes.id"), nullable=True, index=True)
    suggested_distance_m: Mapped[float | None] = mapped_column(Float, nullable=True)
    is_simulated: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)


class UserSession(Base):
    __tablename__ = "user_sessions"

    user_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    last_lane_id: Mapped[int | None] = mapped_column(ForeignKey("lanes.id"), nullable=True)
    language: Mapped[str] = mapped_column(String(8), nullable=False, default="en")
    updated_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, default=utcnow)

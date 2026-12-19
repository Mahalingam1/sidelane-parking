"""Core parking search, status decay, load spreading, and report handling."""

from __future__ import annotations

import hashlib
from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.models import Lane, Report, RequestLog, utcnow
from app.services.geo import estimate_walk_minutes, google_maps_url, haversine_m

STATUS_PENALTY_M: dict[str, float] = {
    "FREE": 0.0,
    "LIKELY_FREE": 140.0,
    "UNKNOWN": 260.0,
    "FULL": 1000.0,
}

LOAD_SPREAD_PENALTY_M = 350.0


def hash_phone(raw_phone: str) -> str:
    """Return salted SHA-256 hex digest of a phone number or session identifier."""
    normalized = (raw_phone or "").strip().lower()
    payload = f"{settings.phone_hash_salt}:{normalized}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def effective_status(lane: Lane, now: datetime | None = None) -> tuple[str, int]:
    """Apply time-based confidence decay to a lane's stored status.

    Rules:
    - Older than 120 min (2 h) -> UNKNOWN
    - Older than 45 min and stored status is FREE -> LIKELY_FREE
    Returns (decayed_status, minutes_since_update).
    """
    ref = now or utcnow()
    last_updated = lane.last_updated or ref
    delta_min = max(0, int((ref - last_updated).total_seconds() // 60))

    stored = (lane.status or "UNKNOWN").upper()
    if delta_min > settings.decay_unknown_minutes:
        return "UNKNOWN", delta_min
    if delta_min > settings.decay_likely_free_minutes and stored == "FREE":
        return "LIKELY_FREE", delta_min
    if stored not in STATUS_PENALTY_M:
        return "UNKNOWN", delta_min
    return stored, delta_min


def _recent_suggestion_counts(
    db: Session,
    now: datetime,
    window_minutes: int | None = None,
) -> dict[int, int]:
    """Count distinct users suggested each lane in the recent window (for load spreading)."""
    win = window_minutes if window_minutes is not None else settings.load_spread_window_minutes
    cutoff = now - timedelta(minutes=win)
    rows = db.execute(
        select(RequestLog.suggested_lane_id, RequestLog.user_hash).where(
            RequestLog.suggested_lane_id.is_not(None),
            RequestLog.created_at >= cutoff,
        )
    ).all()

    by_lane: dict[int, set[str]] = {}
    for lane_id, uhash in rows:
        if lane_id is None:
            continue
        by_lane.setdefault(int(lane_id), set()).add(uhash)
    return {lane_id: len(users) for lane_id, users in by_lane.items()}


def find_nearest_lanes(
    db: Session,
    lat: float,
    lng: float,
    user_hash: str | None = None,
    now: datetime | None = None,
    max_results: int = 3,
    radius_m: float | None = None,
) -> tuple[list[dict], bool]:
    """Find top nearby lanes within radius_m, combining distance, status, and load spreading.

    Returns (suggestions_list, load_spread_applied).
    Skips FULL lanes unless no non-FULL lanes exist within radius.
    """
    ref = now or utcnow()
    rad = radius_m if radius_m is not None else settings.search_radius_m
    lanes = db.execute(select(Lane)).scalars().all()
    recent_counts = _recent_suggestion_counts(db, ref)

    candidates: list[dict] = []
    for lane in lanes:
        dist = haversine_m(lat, lng, lane.lat, lane.lng)
        if dist > rad:
            continue

        status, minutes_ago = effective_status(lane, ref)
        recent_users = recent_counts.get(lane.id, 0)
        is_hot = recent_users >= settings.load_spread_user_threshold

        score = dist + STATUS_PENALTY_M.get(status, 260.0)
        if is_hot:
            score += LOAD_SPREAD_PENALTY_M

        candidates.append(
            {
                "id": lane.id,
                "name": lane.name,
                "area": lane.area,
                "lat": lane.lat,
                "lng": lane.lng,
                "capacity": lane.capacity,
                "current_free": lane.current_free,
                "status": status,
                "stored_status": lane.status,
                "minutes_ago": minutes_ago,
                "last_updated": lane.last_updated.isoformat() if lane.last_updated else None,
                "verified": lane.verified,
                "notes": lane.notes,
                "distance_m": round(dist),
                "walk_min": estimate_walk_minutes(dist, settings.walking_speed_m_per_min),
                "maps_url": google_maps_url(lane.lat, lane.lng),
                "recent_suggestions": recent_users,
                "load_spread_penalized": is_hot,
                "score": round(score, 2),
            }
        )

    if not candidates:
        return [], False

    non_full = [c for c in candidates if c["status"] != "FULL"]
    pool = non_full if non_full else candidates
    pool.sort(key=lambda item: (item["score"], item["distance_m"]))

    top = pool[:max_results]
    spread_applied = any(c["load_spread_penalized"] for c in pool[: max_results + 1]) and len(pool) > 1
    return top, spread_applied


def record_report(
    db: Session,
    lane_id: int,
    user_hash: str,
    outcome: str,
    now: datetime | None = None,
    is_simulated: bool = False,
) -> Lane | None:
    """Apply a user PARKED/FULL report to a lane and persist the Report record."""
    ref = now or utcnow()
    outcome_up = outcome.upper()
    if outcome_up not in ("PARKED", "FULL"):
        raise ValueError(f"Unsupported report outcome: {outcome}")

    lane = db.get(Lane, lane_id)
    if lane is None:
        return None

    if outcome_up == "PARKED":
        lane.current_free = max(0, lane.current_free - 1)
        lane.status = "FULL" if lane.current_free == 0 else "FREE"
    else:
        lane.current_free = 0
        lane.status = "FULL"

    lane.last_updated = ref

    report = Report(
        lane_id=lane.id,
        user_hash=user_hash,
        outcome=outcome_up,
        created_at=ref,
        is_simulated=is_simulated,
    )
    db.add(report)
    db.commit()
    db.refresh(lane)
    return lane


def override_lane_status(
    db: Session,
    lane_id: int,
    new_status: str,
    now: datetime | None = None,
) -> Lane | None:
    """Admin manual override to mark a lane FREE or FULL."""
    ref = now or utcnow()
    status_up = new_status.upper()
    if status_up not in ("FREE", "LIKELY_FREE", "FULL", "UNKNOWN"):
        raise ValueError(f"Invalid status: {new_status}")

    lane = db.get(Lane, lane_id)
    if lane is None:
        return None

    lane.status = status_up
    if status_up == "FULL":
        lane.current_free = 0
    elif status_up in ("FREE", "LIKELY_FREE"):
        lane.current_free = max(1, lane.capacity // 2)
    lane.last_updated = ref

    db.commit()
    db.refresh(lane)
    return lane

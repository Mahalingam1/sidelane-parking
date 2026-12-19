"""Protected admin dashboard page and JSON APIs."""

from __future__ import annotations

import secrets
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models import Lane
from app.services.geo import google_maps_url
from app.services.metrics import compute_dashboard_metrics, simulate_demo_traffic
from app.services.parking import effective_status, override_lane_status

STATIC_DIR = Path(__file__).resolve().parent.parent / "static"
security = HTTPBasic()

router = APIRouter(tags=["admin"])


def require_admin(credentials: HTTPBasicCredentials = Depends(security)) -> str:
    """Validate HTTP Basic Auth password against ADMIN_PASSWORD from .env."""
    valid_user = secrets.compare_digest(credentials.username, settings.admin_username)
    valid_pass = secrets.compare_digest(credentials.password, settings.admin_password)
    if not (valid_user and valid_pass):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid admin credentials",
            headers={"WWW-Authenticate": 'Basic realm="ParkSaathi Admin"'},
        )
    return credentials.username


class OverrideRequest(BaseModel):
    status: str


@router.get("/admin", include_in_schema=False)
def admin_page(_: str = Depends(require_admin)) -> FileResponse:
    return FileResponse(STATIC_DIR / "admin.html")


@router.get("/api/admin/lanes")
def admin_lanes(
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
) -> list[dict]:
    lanes = db.execute(select(Lane).order_by(Lane.area, Lane.name)).scalars().all()
    out: list[dict] = []
    for lane in lanes:
        status_now, minutes_ago = effective_status(lane)
        out.append(
            {
                "id": lane.id,
                "name": lane.name,
                "area": lane.area,
                "lat": lane.lat,
                "lng": lane.lng,
                "capacity": lane.capacity,
                "current_free": lane.current_free,
                "status": status_now,
                "stored_status": lane.status,
                "minutes_ago": minutes_ago,
                "last_updated": lane.last_updated.isoformat() if lane.last_updated else None,
                "verified": lane.verified,
                "notes": lane.notes,
                "maps_url": google_maps_url(lane.lat, lane.lng),
            }
        )
    return out


@router.post("/api/admin/lanes/{lane_id}/override")
def admin_override_lane(
    lane_id: int,
    payload: OverrideRequest,
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
) -> dict:
    try:
        lane = override_lane_status(db, lane_id, payload.status)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if lane is None:
        raise HTTPException(status_code=404, detail="Lane not found")

    status_now, minutes_ago = effective_status(lane)
    return {
        "id": lane.id,
        "name": lane.name,
        "status": status_now,
        "current_free": lane.current_free,
        "minutes_ago": minutes_ago,
    }


@router.get("/api/admin/metrics")
def admin_metrics(
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
) -> dict:
    return compute_dashboard_metrics(db)


@router.post("/api/admin/simulate")
def admin_simulate(
    db: Session = Depends(get_db),
    _: str = Depends(require_admin),
) -> dict:
    added = simulate_demo_traffic(db, count=24)
    metrics = compute_dashboard_metrics(db)
    return {"added": added, "metrics": metrics, "simulated": True}

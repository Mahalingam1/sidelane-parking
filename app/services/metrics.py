"""Impact metrics calculation and clearly-labelled demo traffic simulation."""

from __future__ import annotations

import random
from datetime import datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Lane, Report, RequestLog, utcnow
from app.services.parking import hash_phone


def compute_dashboard_metrics(db: Session, now: datetime | None = None) -> dict:
    """Aggregate real logged metrics for the admin dashboard impact panel."""
    ref = now or utcnow()
    start_of_day = ref.replace(hour=0, minute=0, second=0, microsecond=0)

    requests_today = db.execute(
        select(func.count(RequestLog.id)).where(RequestLog.created_at >= start_of_day)
    ).scalar_one()

    total_requests = db.execute(select(func.count(RequestLog.id))).scalar_one()
    simulated_requests = db.execute(
        select(func.count(RequestLog.id)).where(RequestLog.is_simulated.is_(True))
    ).scalar_one()

    suggestions_made = db.execute(
        select(func.count(RequestLog.id)).where(RequestLog.resulted_in_suggestion.is_(True))
    ).scalar_one()

    parked_confirmations = db.execute(
        select(func.count(Report.id)).where(Report.outcome == "PARKED")
    ).scalar_one()
    full_reports = db.execute(
        select(func.count(Report.id)).where(Report.outcome == "FULL")
    ).scalar_one()
    simulated_reports = db.execute(
        select(func.count(Report.id)).where(Report.is_simulated.is_(True))
    ).scalar_one()

    avg_walk_distance_m = db.execute(
        select(func.avg(RequestLog.suggested_distance_m)).where(
            RequestLog.resulted_in_suggestion.is_(True),
            RequestLog.suggested_distance_m.is_not(None),
        )
    ).scalar_one()

    area_rows = db.execute(
        select(RequestLog.area, func.count(RequestLog.id))
        .group_by(RequestLog.area)
        .order_by(func.count(RequestLog.id).desc())
    ).all()
    requests_by_area = {
        (area if area else "Unmatched"): int(cnt) for area, cnt in area_rows
    }

    lang_rows = db.execute(
        select(RequestLog.language, func.count(RequestLog.id))
        .group_by(RequestLog.language)
        .order_by(func.count(RequestLog.id).desc())
    ).all()
    requests_by_language = {lang: int(cnt) for lang, cnt in lang_rows}

    input_rows = db.execute(
        select(RequestLog.input_type, func.count(RequestLog.id)).group_by(RequestLog.input_type)
    ).all()
    requests_by_input = {itype: int(cnt) for itype, cnt in input_rows}

    return {
        "requests_today": int(requests_today),
        "total_requests": int(total_requests),
        "real_requests": int(total_requests - simulated_requests),
        "simulated_requests": int(simulated_requests),
        "suggestions_made": int(suggestions_made),
        "parked_confirmations": int(parked_confirmations),
        "full_reports": int(full_reports),
        "simulated_reports": int(simulated_reports),
        "main_street_cars_avoided": int(parked_confirmations),
        "avg_walking_distance_m": round(float(avg_walk_distance_m), 1)
        if avg_walk_distance_m is not None
        else 0.0,
        "requests_by_area": requests_by_area,
        "requests_by_language": requests_by_language,
        "requests_by_input": requests_by_input,
        "contains_simulated_data": (simulated_requests > 0 or simulated_reports > 0),
    }


def simulate_demo_traffic(db: Session, count: int = 24, now: datetime | None = None) -> dict:
    """Insert clearly labelled simulated requests and reports for live demo presentation."""
    ref = now or utcnow()
    lanes = db.execute(select(Lane)).scalars().all()
    if not lanes:
        return {"requests_added": 0, "reports_added": 0}

    rng = random.Random()
    langs = ["en", "en", "hi", "mr", "mr", "hi"]
    input_types = ["location", "location", "text", "text", "voice"]
    added_requests = 0
    added_reports = 0

    for i in range(count):
        lane = rng.choice(lanes)
        lang = rng.choice(langs)
        itype = rng.choice(input_types)
        created_at = ref - timedelta(minutes=rng.randint(2, 180))
        user_hash = hash_phone(f"sim-user-{i}-{rng.randint(1000, 9999)}")
        dist_m = round(rng.uniform(75.0, 520.0), 1)

        db.add(
            RequestLog(
                user_hash=user_hash,
                language=lang,
                input_type=itype,
                area=lane.area,
                created_at=created_at,
                resulted_in_suggestion=True,
                suggested_lane_id=lane.id,
                suggested_distance_m=dist_m,
                is_simulated=True,
            )
        )
        added_requests += 1

        # ~45% of simulated drivers send a confirmation report
        if rng.random() < 0.45:
            outcome = "PARKED" if rng.random() < 0.8 else "FULL"
            db.add(
                Report(
                    lane_id=lane.id,
                    user_hash=user_hash,
                    outcome=outcome,
                    created_at=created_at + timedelta(minutes=2),
                    is_simulated=True,
                )
            )
            added_reports += 1

    db.commit()
    return {"requests_added": added_requests, "reports_added": added_reports}

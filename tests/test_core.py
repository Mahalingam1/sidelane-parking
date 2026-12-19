"""Unit tests for ParkSaathi Nagpur core services."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker

from app.db import Base
from app.models import Landmark, Lane, RequestLog
from app.services.geo import estimate_walk_minutes, haversine_m
from app.services.language import detect_language
from app.services.parking import (
    effective_status,
    find_nearest_lanes,
    hash_phone,
    record_report,
)
from app.services.places import resolve_landmark


@pytest.fixture()
def db_session() -> Session:
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, future=True)
    with TestingSession() as session:
        yield session


def _now() -> datetime:
    return datetime(2026, 12, 19, 10, 0, 0, tzinfo=timezone.utc).replace(tzinfo=None)


def test_haversine_and_walk_time() -> None:
    # ~111 m per 0.001 deg latitude
    dist = haversine_m(21.1430, 79.0800, 21.1440, 79.0800)
    assert 105 <= dist <= 118
    assert estimate_walk_minutes(dist) == 2
    assert estimate_walk_minutes(50) == 1
    assert estimate_walk_minutes(160) == 2


def test_phone_hashing_salted_and_irreversible() -> None:
    h1 = hash_phone("whatsapp:+919800000001")
    h2 = hash_phone("whatsapp:+919800000002")
    assert len(h1) == 64
    assert h1 != h2
    assert "9800000001" not in h1


def test_status_decay() -> None:
    now = _now()
    fresh = Lane(name="A", area="Sitabuldi", lat=21.14, lng=79.08, capacity=10, current_free=5, status="FREE", last_updated=now - timedelta(minutes=10))
    stale_free = Lane(name="B", area="Sitabuldi", lat=21.14, lng=79.08, capacity=10, current_free=5, status="FREE", last_updated=now - timedelta(minutes=60))
    very_old = Lane(name="C", area="Sitabuldi", lat=21.14, lng=79.08, capacity=10, current_free=5, status="FREE", last_updated=now - timedelta(minutes=150))

    assert effective_status(fresh, now) == ("FREE", 10)
    assert effective_status(stale_free, now) == ("LIKELY_FREE", 60)
    assert effective_status(very_old, now) == ("UNKNOWN", 150)


def test_nearest_search_ranking_and_load_spreading(db_session: Session) -> None:
    now = _now()
    # User at (21.1430, 79.0800)
    lane_free_near = Lane(name="Free Near", area="Sitabuldi", lat=21.1435, lng=79.0800, capacity=10, current_free=5, status="FREE", last_updated=now - timedelta(minutes=5))
    lane_full_closest = Lane(name="Full Closest", area="Sitabuldi", lat=21.1431, lng=79.0800, capacity=10, current_free=0, status="FULL", last_updated=now - timedelta(minutes=2))
    lane_free_mid = Lane(name="Free Mid", area="Sitabuldi", lat=21.1444, lng=79.0800, capacity=10, current_free=6, status="FREE", last_updated=now - timedelta(minutes=5))
    lane_far = Lane(name="Too Far", area="Sadar", lat=21.1610, lng=79.0785, capacity=10, current_free=5, status="FREE", last_updated=now - timedelta(minutes=5))

    db_session.add_all([lane_free_near, lane_full_closest, lane_free_mid, lane_far])
    db_session.commit()

    results, spread = find_nearest_lanes(db_session, 21.1430, 79.0800, now=now)
    names = [r["name"] for r in results]
    assert "Full Closest" not in names
    assert "Too Far" not in names
    assert names[0] == "Free Near"
    assert spread is False

    # Simulate 3 distinct users recently sent to "Free Near" -> triggers load spreading
    for i in range(3):
        db_session.add(
            RequestLog(
                user_hash=f"user-{i}",
                language="en",
                input_type="location",
                area="Sitabuldi",
                created_at=now - timedelta(minutes=2),
                resulted_in_suggestion=True,
                suggested_lane_id=lane_free_near.id,
                suggested_distance_m=55.0,
            )
        )
    db_session.commit()

    results2, spread2 = find_nearest_lanes(db_session, 21.1430, 79.0800, now=now)
    assert spread2 is True
    assert results2[0]["name"] == "Free Mid"


def test_nearest_search_returns_full_if_only_option(db_session: Session) -> None:
    now = _now()
    db_session.add(
        Lane(name="Only Full", area="Sitabuldi", lat=21.1432, lng=79.0800, capacity=5, current_free=0, status="FULL", last_updated=now)
    )
    db_session.commit()
    results, _ = find_nearest_lanes(db_session, 21.1430, 79.0800, now=now)
    assert len(results) == 1
    assert results[0]["status"] == "FULL"


def test_language_detection() -> None:
    assert detect_language("parking near Variety Square") == "en"
    assert detect_language("सीताबर्डी में पार्किंग कहाँ है?") == "hi"
    assert detect_language("धरमपेठ जवळ पार्किंग कुठे आहे?") == "mr"
    assert detect_language("सदर मार्केट में गाड़ी कहां खड़ी करें") == "hi"
    assert detect_language("सदर मध्ये पार्किंग पाहिजे") == "mr"


def test_place_resolution_english_hindi_marathi(db_session: Session) -> None:
    db_session.add_all(
        [
            Landmark(name="Sitabuldi Fort", area="Sitabuldi", lat=21.1456, lng=79.0825, aliases=["sitabuldi", "burdi", "सीताबर्डी"]),
            Landmark(name="Dharampeth Main Road", area="Dharampeth", lat=21.1416, lng=79.0622, aliases=["dharampeth", "धरमपेठ"]),
            Landmark(name="Sadar Market", area="Sadar", lat=21.1614, lng=79.0785, aliases=["sadar", "sadar bazaar", "सदर"]),
        ]
    )
    db_session.commit()

    lm_en, score_en = resolve_landmark(db_session, "parking near dharmpeth")
    assert lm_en is not None and lm_en.name == "Dharampeth Main Road" and score_en >= 75

    lm_hi, _ = resolve_landmark(db_session, "सीताबर्डी में पार्किंग चाहिए")
    assert lm_hi is not None and lm_hi.name == "Sitabuldi Fort"

    lm_mr, _ = resolve_landmark(db_session, "सदर जवळ पार्किंग कुठे आहे")
    assert lm_mr is not None and lm_mr.name == "Sadar Market"

    lm_none, _ = resolve_landmark(db_session, "completely unknown planet mars")
    assert lm_none is None

    lm_generic, _ = resolve_landmark(db_session, "need parking")
    assert lm_generic is None


def test_report_handling_parked_and_full(db_session: Session) -> None:
    now = _now()
    lane = Lane(name="Test Lane", area="Sadar", lat=21.161, lng=79.078, capacity=5, current_free=2, status="FREE", last_updated=now - timedelta(minutes=30))
    db_session.add(lane)
    db_session.commit()

    updated = record_report(db_session, lane.id, "hash-1", "PARKED", now=now)
    assert updated is not None
    assert updated.current_free == 1
    assert updated.status == "FREE"
    assert updated.last_updated == now

    updated2 = record_report(db_session, lane.id, "hash-2", "PARKED", now=now + timedelta(minutes=1))
    assert updated2 is not None
    assert updated2.current_free == 0
    assert updated2.status == "FULL"

    updated3 = record_report(db_session, lane.id, "hash-3", "FULL", now=now + timedelta(minutes=2))
    assert updated3 is not None
    assert updated3.current_free == 0
    assert updated3.status == "FULL"

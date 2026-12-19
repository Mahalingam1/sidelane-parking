"""Idempotent seed script for ParkSaathi Nagpur.

ALL coordinates, capacities, and initial statuses are PLACEHOLDER data
and MUST be verified on the ground with NMC / Nagpur Traffic Police before
any real-world deployment.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from sqlalchemy import select

from app.db import SessionLocal, init_db
from app.models import Landmark, Lane

PLACEHOLDER_NOTE = "PLACEHOLDER - verify on ground with NMC/traffic police before real use"


def _utc_ago(minutes: int) -> datetime:
    return (datetime.now(timezone.utc) - timedelta(minutes=minutes)).replace(tzinfo=None)


SEED_LANES: list[dict] = [
    # --- Sitabuldi (6 side lanes around Variety Square, Burdi, Sitabuldi Fort) ---
    {
        "name": "Modi No. 2 Side Lane (Sitabuldi)",
        "area": "Sitabuldi",
        "lat": 21.1436,
        "lng": 79.0820,
        "capacity": 14,
        "current_free": 7,
        "status": "FREE",
        "minutes_ago": 8,
    },
    {
        "name": "Modi No. 3 Behind Market Lane",
        "area": "Sitabuldi",
        "lat": 21.1424,
        "lng": 79.0815,
        "capacity": 12,
        "current_free": 5,
        "status": "FREE",
        "minutes_ago": 15,
    },
    {
        "name": "Abhyankar Road Cross Lane A",
        "area": "Sitabuldi",
        "lat": 21.1444,
        "lng": 79.0793,
        "capacity": 10,
        "current_free": 4,
        "status": "LIKELY_FREE",
        "minutes_ago": 52,
    },
    {
        "name": "Variety Square East Pocket Lane",
        "area": "Sitabuldi",
        "lat": 21.1428,
        "lng": 79.0798,
        "capacity": 8,
        "current_free": 0,
        "status": "FULL",
        "minutes_ago": 12,
    },
    {
        "name": "Jhansi Rani Chowk Side Strip",
        "area": "Sitabuldi",
        "lat": 21.1419,
        "lng": 79.0779,
        "capacity": 16,
        "current_free": 6,
        "status": "FREE",
        "minutes_ago": 20,
    },
    {
        "name": "Empress Mall Back Service Lane",
        "area": "Sitabuldi",
        "lat": 21.1456,
        "lng": 79.0861,
        "capacity": 20,
        "current_free": 9,
        "status": "FREE",
        "minutes_ago": 18,
    },
    # --- Dharampeth (6 side lanes around West High Court Rd, Law College Sq, Shankar Nagar) ---
    {
        "name": "Dharampeth Zenda Chowk By-Lane",
        "area": "Dharampeth",
        "lat": 21.1422,
        "lng": 79.0628,
        "capacity": 12,
        "current_free": 5,
        "status": "FREE",
        "minutes_ago": 11,
    },
    {
        "name": "North Ambazari Service Pocket",
        "area": "Dharampeth",
        "lat": 21.1404,
        "lng": 79.0615,
        "capacity": 10,
        "current_free": 4,
        "status": "LIKELY_FREE",
        "minutes_ago": 60,
    },
    {
        "name": "Traffic Park West Side Lane",
        "area": "Dharampeth",
        "lat": 21.1410,
        "lng": 79.0644,
        "capacity": 15,
        "current_free": 8,
        "status": "FREE",
        "minutes_ago": 6,
    },
    {
        "name": "Law College Square South Lane",
        "area": "Dharampeth",
        "lat": 21.1459,
        "lng": 79.0612,
        "capacity": 12,
        "current_free": 3,
        "status": "FREE",
        "minutes_ago": 27,
    },
    {
        "name": "Khare Town Inner Cross Lane",
        "area": "Dharampeth",
        "lat": 21.1394,
        "lng": 79.0598,
        "capacity": 10,
        "current_free": 2,
        "status": "LIKELY_FREE",
        "minutes_ago": 135,
    },
    {
        "name": "Shankar Nagar Side Street 2",
        "area": "Dharampeth",
        "lat": 21.1380,
        "lng": 79.0629,
        "capacity": 14,
        "current_free": 0,
        "status": "FULL",
        "minutes_ago": 9,
    },
    # --- Sadar (6 side lanes around Residency Rd, Sadar Market, Liberty/Mount Rd) ---
    {
        "name": "Residency Road Side Lane 1 (Sadar)",
        "area": "Sadar",
        "lat": 21.1618,
        "lng": 79.0772,
        "capacity": 16,
        "current_free": 7,
        "status": "FREE",
        "minutes_ago": 14,
    },
    {
        "name": "Mount Road Inner Alley (Sadar)",
        "area": "Sadar",
        "lat": 21.1602,
        "lng": 79.0794,
        "capacity": 12,
        "current_free": 5,
        "status": "FREE",
        "minutes_ago": 22,
    },
    {
        "name": "Sadar Bazaar Post Office Lane",
        "area": "Sadar",
        "lat": 21.1629,
        "lng": 79.0790,
        "capacity": 10,
        "current_free": 4,
        "status": "LIKELY_FREE",
        "minutes_ago": 55,
    },
    {
        "name": "Chaoni Link Side Strip",
        "area": "Sadar",
        "lat": 21.1640,
        "lng": 79.0778,
        "capacity": 14,
        "current_free": 6,
        "status": "FREE",
        "minutes_ago": 19,
    },
    {
        "name": "Mohan Nagar West By-Lane",
        "area": "Sadar",
        "lat": 21.1588,
        "lng": 79.0806,
        "capacity": 12,
        "current_free": 0,
        "status": "FULL",
        "minutes_ago": 17,
    },
    {
        "name": "St. Ursula School Adjacent Lane",
        "area": "Sadar",
        "lat": 21.1595,
        "lng": 79.0764,
        "capacity": 10,
        "current_free": 3,
        "status": "UNKNOWN",
        "minutes_ago": 160,
    },
]


SEED_LANDMARKS: list[dict] = [
    {
        "name": "Sitabuldi Fort",
        "area": "Sitabuldi",
        "lat": 21.1456,
        "lng": 79.0825,
        "aliases": [
            "sitabuldi",
            "burdi",
            "buldi",
            "sitabuldi fort",
            "sitaburdi",
            "सीताबर्डी",
            "सीताबर्डी किला",
            "सीताबर्डी किल्ला",
            "बर्डी",
        ],
    },
    {
        "name": "Variety Square",
        "area": "Sitabuldi",
        "lat": 21.1432,
        "lng": 79.0805,
        "aliases": [
            "variety square",
            "variety chowk",
            "verity square",
            "sitabuldi main road",
            "burdi main road",
            "वेरायटी चौक",
            "व्हरायटी चौक",
            "व्हेरायटी चौक",
        ],
    },
    {
        "name": "Jhansi Rani Square",
        "area": "Sitabuldi",
        "lat": 21.1419,
        "lng": 79.0785,
        "aliases": [
            "jhansi rani square",
            "jhansi rani chowk",
            "jhansi chowk",
            "झांसी रानी चौक",
            "झाशी राणी चौक",
        ],
    },
    {
        "name": "Empress Mall",
        "area": "Sitabuldi",
        "lat": 21.1459,
        "lng": 79.0865,
        "aliases": [
            "empress mall",
            "empress city",
            "empress mall area",
            "इंप्रेस मॉल",
            "एम्प्रेस मॉल",
        ],
    },
    {
        "name": "Zero Mile",
        "area": "Sitabuldi",
        "lat": 21.1498,
        "lng": 79.0806,
        "aliases": [
            "zero mile",
            "zero mile stone",
            "zero mile freedom park",
            "जीरो माइल",
            "झिरो माईल",
        ],
    },
    {
        "name": "Dharampeth Main Road",
        "area": "Dharampeth",
        "lat": 21.1416,
        "lng": 79.0622,
        "aliases": [
            "dharampeth",
            "dharampeth main road",
            "west high court road",
            "whc road",
            "zenda chowk",
            "धरमपेठ",
            "धरमपेठ मेन रोड",
            "झेंडा चौक",
        ],
    },
    {
        "name": "Law College Square",
        "area": "Dharampeth",
        "lat": 21.1463,
        "lng": 79.0616,
        "aliases": [
            "law college square",
            "law college chowk",
            "law college",
            "लॉ कॉलेज चौक",
            "विधी महाविद्यालय चौक",
        ],
    },
    {
        "name": "Shankar Nagar Square",
        "area": "Dharampeth",
        "lat": 21.1384,
        "lng": 79.0625,
        "aliases": [
            "shankar nagar",
            "shankar nagar square",
            "shankar nagar chowk",
            "शंकर नगर",
            "शंकर नगर चौक",
        ],
    },
    {
        "name": "Traffic Park Dharampeth",
        "area": "Dharampeth",
        "lat": 21.1409,
        "lng": 79.0648,
        "aliases": [
            "traffic park",
            "children traffic park",
            "ट्राफिक पार्क",
            "ट्रैफिक पार्क",
        ],
    },
    {
        "name": "Sadar Market",
        "area": "Sadar",
        "lat": 21.1614,
        "lng": 79.0785,
        "aliases": [
            "sadar",
            "sadar market",
            "sadar bazaar",
            "residency road",
            "सदर",
            "सदर बाजार",
            "सदर मार्केट",
        ],
    },
    {
        "name": "Mount Road Sadar",
        "area": "Sadar",
        "lat": 21.1598,
        "lng": 79.0790,
        "aliases": [
            "mount road",
            "liberty talkies",
            "liberty square",
            "माउंट रोड",
            "लिबर्टी चौक",
        ],
    },
    {
        "name": "Chaoni Sadar",
        "area": "Sadar",
        "lat": 21.1642,
        "lng": 79.0780,
        "aliases": [
            "chaoni",
            "chhaoni",
            "chhawani",
            "छावनी",
        ],
    },
    {
        "name": "Medical Square",
        "area": "Outside Pilot",
        "lat": 21.1292,
        "lng": 79.0996,
        "aliases": [
            "medical square",
            "medical chowk",
            "gmc nagpur",
            "मेडिकल चौक",
            "मेडिकल स्क्वायर",
        ],
    },
    {
        "name": "Rahate Colony",
        "area": "Outside Pilot",
        "lat": 21.1297,
        "lng": 79.0748,
        "aliases": [
            "rahate colony",
            "rahate colony square",
            "रहाटे कॉलोनी",
            "रहाटे कॉलनी",
        ],
    },
]


def seed() -> tuple[int, int]:
    """Insert placeholder lanes and landmarks if missing. Returns (lanes_added, landmarks_added)."""
    init_db()
    lanes_added = 0
    landmarks_added = 0

    with SessionLocal() as db:
        existing_lanes = {
            name: lane
            for name, lane in (
                (row.name, row) for row in db.execute(select(Lane)).scalars().all()
            )
        }
        for item in SEED_LANES:
            if item["name"] in existing_lanes:
                continue
            lane = Lane(
                name=item["name"],
                area=item["area"],
                lat=item["lat"],
                lng=item["lng"],
                capacity=item["capacity"],
                current_free=item["current_free"],
                status=item["status"],
                last_updated=_utc_ago(item["minutes_ago"]),
                verified=False,
                notes=PLACEHOLDER_NOTE,
            )
            db.add(lane)
            lanes_added += 1

        existing_landmarks = {
            row.name for row in db.execute(select(Landmark)).scalars().all()
        }
        for item in SEED_LANDMARKS:
            if item["name"] in existing_landmarks:
                continue
            lm = Landmark(
                name=item["name"],
                area=item["area"],
                lat=item["lat"],
                lng=item["lng"],
                aliases=item["aliases"],
            )
            db.add(lm)
            landmarks_added += 1

        db.commit()

    return lanes_added, landmarks_added


if __name__ == "__main__":
    la, lma = seed()
    with SessionLocal() as db:
        total_lanes = db.query(Lane).count()
        total_landmarks = db.query(Landmark).count()
    print(f"Seed complete: +{la} lanes (total {total_lanes}), +{lma} landmarks (total {total_landmarks})")

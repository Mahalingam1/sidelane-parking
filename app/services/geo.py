"""Geographic distance and walking-time utilities."""

from __future__ import annotations

import math

EARTH_RADIUS_M = 6_371_000.0


def haversine_m(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Return great-circle distance in meters between two WGS84 coordinates."""
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lng2 - lng1)

    a = (
        math.sin(d_phi / 2.0) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2.0) ** 2
    )
    c = 2.0 * math.atan2(math.sqrt(a), math.sqrt(max(0.0, 1.0 - a)))
    return EARTH_RADIUS_M * c


def estimate_walk_minutes(distance_m: float, speed_m_per_min: float = 80.0) -> int:
    """Estimate walking time in whole minutes (~80 m/min), minimum 1 minute."""
    if distance_m <= 0:
        return 1
    return max(1, math.ceil(distance_m / speed_m_per_min))


def google_maps_url(lat: float, lng: float) -> str:
    """Build a direct Google Maps search link for a coordinate pair."""
    return f"https://www.google.com/maps/search/?api=1&query={lat:.6f},{lng:.6f}"

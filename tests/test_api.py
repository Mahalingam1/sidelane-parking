"""End-to-end API integration tests using an isolated temporary SQLite database."""

from __future__ import annotations

import os
import sys
import tempfile
import xml.etree.ElementTree as ET
from importlib import reload

import pytest
from fastapi.testclient import TestClient


@pytest.fixture()
def client(tmp_path):
    db_file = tmp_path / "test_parksaathi.db"
    old_url = os.environ.get("DATABASE_URL")
    os.environ["DATABASE_URL"] = f"sqlite:///{db_file.as_posix()}"

    # Reload modules bound to engine/settings so each test gets an isolated DB.
    for mod in (
        "app.config",
        "app.db",
        "app.models",
        "seed",
        "app.routes.chat",
        "app.routes.admin",
        "app.routes.whatsapp",
        "app.main",
    ):
        if mod in sys.modules:
            reload(sys.modules[mod])

    import seed
    import app.main

    seed.seed()
    with TestClient(app.main.app) as tc:
        yield tc

    if old_url is None:
        os.environ.pop("DATABASE_URL", None)
    else:
        os.environ["DATABASE_URL"] = old_url


def test_health_and_frontend_pages(client: TestClient) -> None:
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/chat").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/style.css").status_code == 200
    assert len(client.get("/api/landmarks").json()) == 14


def test_chat_en_hi_mr_location_and_report(client: TestClient) -> None:
    # English landmark query
    r_en = client.post("/api/chat", json={"session_id": "u-en", "message": "Variety Square"}).json()
    assert r_en["language"] == "en"
    assert len(r_en["suggestions"]) >= 2
    assert "Maps: https://www.google.com/maps/search/?api=1&query=" in r_en["reply"]
    assert "updated " in r_en["reply"]
    assert r_en["show_quick_replies"] is True

    # Marathi query
    r_mr = client.post(
        "/api/chat", json={"session_id": "u-mr", "message": "धरमपेठ जवळ पार्किंग कुठे आहे?"}
    ).json()
    assert r_mr["language"] == "mr"
    assert "मॅप्स:" in r_mr["reply"]
    assert len(r_mr["suggestions"]) >= 1

    # Hindi query
    r_hi = client.post(
        "/api/chat", json={"session_id": "u-hi", "message": "सीताबर्डी में पार्किंग कहाँ है?"}
    ).json()
    assert r_hi["language"] == "hi"
    assert "मैप्स:" in r_hi["reply"]

    # Location pin + confirm parked ("1")
    r_pin = client.post(
        "/api/chat", json={"session_id": "u-pin", "lat": 21.1614, "lng": 79.0785}
    ).json()
    assert r_pin["area"] == "Sadar"
    assert r_pin["show_quick_replies"] is True

    r_parked = client.post("/api/chat", json={"session_id": "u-pin", "message": "1"}).json()
    assert "parked" in r_parked["reply"].lower()

    # Outside pilot area honest message
    r_med = client.post("/api/chat", json={"session_id": "u-med", "message": "Medical Square"}).json()
    assert "600 m" in r_med["reply"]


def test_admin_auth_override_and_simulation(client: TestClient) -> None:
    assert client.get("/admin").status_code == 401
    assert client.get("/api/admin/lanes").status_code == 401

    auth = ("admin", "parksaathi-admin")
    assert client.get("/admin", auth=auth).status_code == 200

    lanes = client.get("/api/admin/lanes", auth=auth).json()
    assert len(lanes) == 18
    assert all(lane["verified"] is False for lane in lanes)

    target_id = lanes[0]["id"]
    ov = client.post(
        f"/api/admin/lanes/{target_id}/override",
        json={"status": "FULL"},
        auth=auth,
    ).json()
    assert ov["status"] == "FULL"
    assert ov["current_free"] == 0

    sim = client.post("/api/admin/simulate", auth=auth).json()
    assert sim["simulated"] is True
    assert sim["metrics"]["contains_simulated_data"] is True
    assert sim["metrics"]["simulated_requests"] == 24
    assert sim["metrics"]["main_street_cars_avoided"] >= 0


def test_whatsapp_webhook_twiml_and_voice_fallback(client: TestClient) -> None:
    # Text query
    res_txt = client.post(
        "/webhook/whatsapp",
        data={"From": "whatsapp:+919800001111", "Body": "Sadar Market"},
    )
    assert res_txt.status_code == 200
    assert "application/xml" in res_txt.headers["content-type"]
    root = ET.fromstring(res_txt.text)
    msg = root.findtext("Message") or ""
    assert "Maps:" in msg

    # Location pin query
    res_loc = client.post(
        "/webhook/whatsapp",
        data={
            "From": "whatsapp:+919800002222",
            "Latitude": "21.1432",
            "Longitude": "79.0805",
        },
    )
    assert res_loc.status_code == 200
    root_loc = ET.fromstring(res_loc.text)
    assert "Maps:" in (root_loc.findtext("Message") or "")

    # Confirm "2" (FULL) after location suggestion
    res_full = client.post(
        "/webhook/whatsapp",
        data={"From": "whatsapp:+919800002222", "Body": "2"},
    )
    assert res_full.status_code == 200
    assert "FULL" in (ET.fromstring(res_full.text).findtext("Message") or "")

    # Voice note graceful degradation when GROQ_API_KEY is unset
    res_voice = client.post(
        "/webhook/whatsapp",
        data={
            "From": "whatsapp:+919800003333",
            "NumMedia": "1",
            "MediaUrl0": "https://api.twilio.com/example.ogg",
            "MediaContentType0": "audio/ogg",
        },
    )
    assert res_voice.status_code == 200
    voice_msg = ET.fromstring(res_voice.text).findtext("Message") or ""
    assert "voice" in voice_msg.lower()

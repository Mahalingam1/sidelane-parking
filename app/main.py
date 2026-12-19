"""FastAPI entrypoint for ParkSaathi Nagpur."""

from __future__ import annotations

import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from app.config import configure_logging
from app.db import SessionLocal, init_db
from app.models import Lane
from app.routes import admin, chat, whatsapp

configure_logging()
logger = logging.getLogger(__name__)
STATIC_DIR = Path(__file__).resolve().parent / "static"


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    # Safe auto-seed on an empty DB so fresh Render/Docker deploys work immediately.
    with SessionLocal() as db:
        has_lanes = db.query(Lane.id).first() is not None
    if not has_lanes:
        from seed import seed

        la, lma = seed()
        logger.info("auto_seeded lanes=%d landmarks=%d", la, lma)
    logger.info("parksaathi_started")
    yield


app = FastAPI(
    title="ParkSaathi Nagpur",
    description="WhatsApp-first side-lane parking finder for Sitabuldi, Dharampeth & Sadar.",
    version="1.0.0",
    lifespan=lifespan,
)

app.mount("/static", StaticFiles(directory=str(STATIC_DIR)), name="static")
app.include_router(chat.router)
app.include_router(admin.router)
app.include_router(whatsapp.router)


@app.get("/", include_in_schema=False)
def root() -> RedirectResponse:
    return RedirectResponse(url="/chat")


@app.get("/chat", include_in_schema=False)
def chat_page() -> FileResponse:
    return FileResponse(STATIC_DIR / "chat.html")


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok", "service": "ParkSaathi Nagpur"}

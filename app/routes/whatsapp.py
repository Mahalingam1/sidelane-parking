"""Twilio WhatsApp Sandbox webhook (POST /webhook/whatsapp)."""

from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from sqlalchemy.orm import Session
from twilio.request_validator import RequestValidator
from twilio.twiml.messaging_response import MessagingResponse

from app.config import settings
from app.db import get_db
from app.i18n import t
from app.services.bot import handle_incoming_message
from app.services.parking import hash_phone
from app.services.voice import transcribe_twilio_audio

logger = logging.getLogger(__name__)
router = APIRouter(tags=["whatsapp"])


def _twiml_response(message_text: str) -> Response:
    resp = MessagingResponse()
    resp.message(message_text)
    return Response(content=str(resp), media_type="application/xml")


def _parse_float(value: str | None) -> float | None:
    if value is None or value == "":
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def _external_request_url(request: Request) -> str:
    """Reconstruct public URL behind ngrok / reverse proxies for Twilio signature check."""
    proto = request.headers.get("x-forwarded-proto") or request.url.scheme
    host = request.headers.get("x-forwarded-host") or request.headers.get("host") or request.url.netloc
    path = request.url.path
    query = request.url.query
    base = f"{proto}://{host}{path}"
    return f"{base}?{query}" if query else base


@router.post("/webhook/whatsapp")
async def whatsapp_webhook(
    request: Request,
    db: Session = Depends(get_db),
) -> Response:
    """Receive form-encoded Twilio WhatsApp messages and reply with TwiML."""
    try:
        form = await request.form()
        params = {k: str(v) for k, v in form.items()}
    except Exception:
        logger.exception("twilio_form_parse_failed")
        return _twiml_response(t("en", "fallback_error"))

    if settings.twilio_validate:
        signature = request.headers.get("X-Twilio-Signature", "")
        validator = RequestValidator(settings.twilio_auth_token)
        url = _external_request_url(request)
        if not settings.twilio_auth_token or not validator.validate(url, params, signature):
            logger.warning("twilio_signature_invalid url=%s", url)
            raise HTTPException(status_code=403, detail="Invalid Twilio signature")

    raw_from = params.get("From", "unknown-sender")
    user_hash = hash_phone(raw_from)
    body = (params.get("Body") or "").strip()
    lat = _parse_float(params.get("Latitude"))
    lng = _parse_float(params.get("Longitude"))
    num_media_raw = params.get("NumMedia", "0")
    try:
        num_media = int(num_media_raw)
    except ValueError:
        num_media = 0

    media_url = params.get("MediaUrl0")
    media_type = params.get("MediaContentType0") or ""

    # Voice note path
    if num_media > 0 and media_url and (media_type.startswith("audio/") or not body):
        logger.info("whatsapp_voice_received content_type=%s", media_type or "unknown")
        transcript, err = transcribe_twilio_audio(media_url, content_type=media_type or None)
        if err or not transcript:
            return _twiml_response(t("en", "voice_unavailable", reason=err or "unavailable"))
        result = handle_incoming_message(
            db,
            user_hash=user_hash,
            text=transcript,
            input_type="voice",
            heard_text=transcript,
        )
        return _twiml_response(result.reply_text)

    input_type = "location" if (lat is not None and lng is not None) else "text"
    logger.info("whatsapp_message_received input_type=%s has_body=%s", input_type, bool(body))

    result = handle_incoming_message(
        db,
        user_hash=user_hash,
        text=body,
        lat=lat,
        lng=lng,
        input_type=input_type,
    )
    return _twiml_response(result.reply_text)

"""Voice note download (Twilio) and transcription (Groq Whisper whisper-large-v3)."""

from __future__ import annotations

import logging
import mimetypes

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

GROQ_TRANSCRIBE_URL = "https://api.groq.com/openai/v1/audio/transcriptions"
GROQ_MODEL = "whisper-large-v3"


def _extension_for_mime(content_type: str | None) -> str:
    if not content_type:
        return ".ogg"
    base = content_type.split(";")[0].strip().lower()
    mapping = {
        "audio/ogg": ".ogg",
        "audio/opus": ".opus",
        "audio/mpeg": ".mp3",
        "audio/mp4": ".m4a",
        "audio/aac": ".aac",
        "audio/wav": ".wav",
        "audio/x-wav": ".wav",
        "audio/amr": ".amr",
        "audio/webm": ".webm",
    }
    if base in mapping:
        return mapping[base]
    guessed = mimetypes.guess_extension(base)
    return guessed or ".ogg"


def transcribe_twilio_audio(
    media_url: str,
    content_type: str | None = None,
    timeout_s: float = 20.0,
) -> tuple[str | None, str | None]:
    """Download audio from Twilio MediaUrl and transcribe via Groq Whisper.

    Returns (transcript_text, error_reason). If error_reason is set, transcript_text is None.
    Degrades gracefully when GROQ_API_KEY or Twilio credentials are not configured.
    """
    if not settings.groq_api_key:
        logger.warning("voice_transcription_skipped reason=missing_groq_api_key")
        return None, "missing GROQ_API_KEY"

    if not settings.twilio_account_sid or not settings.twilio_auth_token:
        logger.warning("voice_transcription_skipped reason=missing_twilio_credentials")
        return None, "missing Twilio credentials"

    try:
        with httpx.Client(timeout=timeout_s, follow_redirects=True) as client:
            audio_resp = client.get(
                media_url,
                auth=(settings.twilio_account_sid, settings.twilio_auth_token),
            )
            audio_resp.raise_for_status()
            audio_bytes = audio_resp.content
            detected_mime = content_type or audio_resp.headers.get("content-type") or "audio/ogg"
    except httpx.HTTPError as exc:
        logger.error("voice_download_failed url=%s err=%s", media_url, exc)
        return None, "could not download voice note"

    if not audio_bytes:
        return None, "empty audio file"

    ext = _extension_for_mime(detected_mime)
    filename = f"voice_note{ext}"

    try:
        with httpx.Client(timeout=timeout_s) as client:
            groq_resp = client.post(
                GROQ_TRANSCRIBE_URL,
                headers={"Authorization": f"Bearer {settings.groq_api_key}"},
                data={"model": GROQ_MODEL},
                files={"file": (filename, audio_bytes, detected_mime.split(";")[0].strip())},
            )
            groq_resp.raise_for_status()
            payload = groq_resp.json()
    except httpx.HTTPError as exc:
        logger.error("groq_whisper_failed err=%s", exc)
        return None, "transcription service error"
    except ValueError:
        return None, "invalid transcription response"

    text = (payload.get("text") or "").strip()
    if not text:
        return None, "no speech detected"

    logger.info("voice_transcribed chars=%d mime=%s", len(text), detected_mime)
    return text, None

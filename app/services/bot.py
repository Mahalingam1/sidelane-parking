"""Unified conversational handler shared by WhatsApp webhook and web chat API."""

from __future__ import annotations

import logging
from dataclasses import dataclass, field
from datetime import datetime, timedelta

from sqlalchemy.orm import Session

from app.config import settings
from app.i18n import format_updated_ago, t
from app.models import Lane, RequestLog, UserSession, utcnow
from app.services.language import detect_language
from app.services.parking import find_nearest_lanes, record_report
from app.services.places import resolve_landmark

logger = logging.getLogger(__name__)

_WELCOME_COMMANDS = {
    "hi",
    "hii",
    "hello",
    "hey",
    "start",
    "help",
    "menu",
    "namaste",
    "namaskar",
    "नमस्ते",
    "नमस्कार",
    "मदद",
    "सुरू",
    "शुरू",
}


@dataclass
class BotReply:
    reply_text: str
    language: str = "en"
    input_type: str = "text"
    area: str | None = None
    suggestions: list[dict] = field(default_factory=list)
    show_quick_replies: bool = False
    heard_text: str | None = None


def _get_session(db: Session, user_hash: str) -> UserSession | None:
    return db.get(UserSession, user_hash)


def _upsert_session(
    db: Session,
    user_hash: str,
    *,
    language: str,
    last_lane_id: int | None = None,
    keep_lane: bool = False,
    now: datetime | None = None,
) -> UserSession:
    ref = now or utcnow()
    sess = db.get(UserSession, user_hash)
    if sess is None:
        sess = UserSession(
            user_hash=user_hash,
            language=language,
            last_lane_id=last_lane_id,
            updated_at=ref,
        )
        db.add(sess)
    else:
        sess.language = language
        if not keep_lane:
            sess.last_lane_id = last_lane_id
        sess.updated_at = ref
    db.commit()
    return sess


def _is_session_fresh(sess: UserSession | None, now: datetime) -> bool:
    if sess is None or sess.last_lane_id is None or sess.updated_at is None:
        return False
    return (now - sess.updated_at) <= timedelta(minutes=settings.session_ttl_minutes)


def _format_suggestions(
    lang: str,
    suggestions: list[dict],
    load_spread_applied: bool,
    heard_prefix: str | None = None,
) -> str:
    lines: list[str] = []
    if heard_prefix:
        lines.append(t(lang, "voice_heard", text=heard_prefix))
        lines.append("")

    lines.append(t(lang, "header_nearest"))
    for idx, lane in enumerate(suggestions, start=1):
        status_label = t(lang, f"status_{lane['status']}")
        updated_label = format_updated_ago(lang, lane["minutes_ago"])
        lines.append(
            t(
                lang,
                "lane_line",
                idx=idx,
                name=lane["name"],
                dist=lane["distance_m"],
                walk=lane["walk_min"],
                status=status_label,
                updated=updated_label,
            )
        )
        lines.append(t(lang, "maps_line", url=lane["maps_url"]))

    if load_spread_applied:
        lines.append(t(lang, "load_spread_note"))
    lines.append(t(lang, "footer_reply"))
    return "\n".join(lines)


def _log_request(
    db: Session,
    *,
    user_hash: str,
    language: str,
    input_type: str,
    area: str | None,
    resulted_in_suggestion: bool,
    suggested_lane_id: int | None = None,
    suggested_distance_m: float | None = None,
    now: datetime | None = None,
) -> None:
    log = RequestLog(
        user_hash=user_hash,
        language=language,
        input_type=input_type,
        area=area,
        created_at=now or utcnow(),
        resulted_in_suggestion=resulted_in_suggestion,
        suggested_lane_id=suggested_lane_id,
        suggested_distance_m=suggested_distance_m,
        is_simulated=False,
    )
    db.add(log)
    db.commit()


def handle_incoming_message(
    db: Session,
    *,
    user_hash: str,
    text: str | None = None,
    lat: float | None = None,
    lng: float | None = None,
    input_type: str = "text",
    heard_text: str | None = None,
    now: datetime | None = None,
) -> BotReply:
    """Process a location pin, text message, or transcribed voice note and return a BotReply."""
    ref = now or utcnow()
    existing_session = _get_session(db, user_hash)
    cleaned_text = (text or "").strip()

    try:
        # 1. Location pin takes priority if coordinates are provided
        if lat is not None and lng is not None:
            lang = existing_session.language if existing_session else "en"
            suggestions, spread_applied = find_nearest_lanes(
                db, lat, lng, user_hash=user_hash, now=ref
            )
            if not suggestions:
                _log_request(
                    db,
                    user_hash=user_hash,
                    language=lang,
                    input_type=input_type,
                    area="Unknown",
                    resulted_in_suggestion=False,
                    now=ref,
                )
                return BotReply(
                    reply_text=t(lang, "no_lanes_nearby", place=t(lang, "your_location")),
                    language=lang,
                    input_type=input_type,
                    heard_text=heard_text,
                )

            top = suggestions[0]
            _upsert_session(db, user_hash, language=lang, last_lane_id=top["id"], now=ref)
            _log_request(
                db,
                user_hash=user_hash,
                language=lang,
                input_type=input_type,
                area=top["area"],
                resulted_in_suggestion=True,
                suggested_lane_id=top["id"],
                suggested_distance_m=float(top["distance_m"]),
                now=ref,
            )
            reply = _format_suggestions(lang, suggestions, spread_applied, heard_prefix=heard_text)
            return BotReply(
                reply_text=reply,
                language=lang,
                input_type=input_type,
                area=top["area"],
                suggestions=suggestions,
                show_quick_replies=True,
                heard_text=heard_text,
            )

        # 2. Empty text fallback
        if not cleaned_text:
            lang = existing_session.language if existing_session else "en"
            return BotReply(
                reply_text=t(lang, "welcome"),
                language=lang,
                input_type=input_type,
                heard_text=heard_text,
            )

        # 3. Quick confirmation reply: "1" = PARKED, "2" = FULL
        compact = cleaned_text.strip(".! ")
        if compact in ("1", "१", "2", "२"):
            lang = existing_session.language if existing_session else "en"
            if not _is_session_fresh(existing_session, ref):
                return BotReply(
                    reply_text=t(lang, "report_no_session"),
                    language=lang,
                    input_type=input_type,
                )
            outcome = "PARKED" if compact in ("1", "१") else "FULL"
            lane = record_report(
                db,
                lane_id=existing_session.last_lane_id,  # type: ignore[arg-type]
                user_hash=user_hash,
                outcome=outcome,
                now=ref,
            )
            if lane is None:
                return BotReply(
                    reply_text=t(lang, "report_no_session"),
                    language=lang,
                    input_type=input_type,
                )
            # Clear last_lane_id after recording so accidental double-taps don't double-decrement.
            _upsert_session(db, user_hash, language=lang, last_lane_id=None, now=ref)
            msg_key = "report_parked" if outcome == "PARKED" else "report_full"
            logger.info("report_recorded outcome=%s lane_id=%d area=%s", outcome, lane.id, lane.area)
            return BotReply(
                reply_text=t(lang, msg_key, lane=lane.name),
                language=lang,
                input_type=input_type,
                area=lane.area,
            )

        # 4. Detect language for text/voice query
        lang = detect_language(cleaned_text)
        _upsert_session(db, user_hash, language=lang, keep_lane=True, now=ref)

        # 5. Greeting / help command
        lowered = cleaned_text.lower().strip("!?., ")
        if lowered in _WELCOME_COMMANDS:
            return BotReply(
                reply_text=t(lang, "welcome"),
                language=lang,
                input_type=input_type,
                heard_text=heard_text,
            )

        # 6. Fuzzy landmark resolution
        landmark, score = resolve_landmark(db, cleaned_text)
        logger.info(
            "place_resolution input_type=%s lang=%s matched=%s score=%.1f",
            input_type,
            lang,
            landmark.name if landmark else None,
            score,
        )

        if landmark is None:
            _log_request(
                db,
                user_hash=user_hash,
                language=lang,
                input_type=input_type,
                area=None,
                resulted_in_suggestion=False,
                now=ref,
            )
            prefix = (t(lang, "voice_heard", text=heard_text) + "\n\n") if heard_text else ""
            return BotReply(
                reply_text=prefix + t(lang, "no_match"),
                language=lang,
                input_type=input_type,
                heard_text=heard_text,
            )

        suggestions, spread_applied = find_nearest_lanes(
            db, landmark.lat, landmark.lng, user_hash=user_hash, now=ref
        )
        if not suggestions:
            _log_request(
                db,
                user_hash=user_hash,
                language=lang,
                input_type=input_type,
                area=landmark.area or "Outside Pilot",
                resulted_in_suggestion=False,
                now=ref,
            )
            prefix = (t(lang, "voice_heard", text=heard_text) + "\n\n") if heard_text else ""
            return BotReply(
                reply_text=prefix + t(lang, "no_lanes_nearby", place=landmark.name),
                language=lang,
                input_type=input_type,
                area=landmark.area or "Outside Pilot",
                heard_text=heard_text,
            )

        top = suggestions[0]
        _upsert_session(db, user_hash, language=lang, last_lane_id=top["id"], now=ref)
        _log_request(
            db,
            user_hash=user_hash,
            language=lang,
            input_type=input_type,
            area=top["area"],
            resulted_in_suggestion=True,
            suggested_lane_id=top["id"],
            suggested_distance_m=float(top["distance_m"]),
            now=ref,
        )
        reply = _format_suggestions(lang, suggestions, spread_applied, heard_prefix=heard_text)
        return BotReply(
            reply_text=reply,
            language=lang,
            input_type=input_type,
            area=top["area"],
            suggestions=suggestions,
            show_quick_replies=True,
            heard_text=heard_text,
        )
    except Exception:
        logger.exception("bot_handler_error input_type=%s", input_type)
        return BotReply(
            reply_text=t("en", "fallback_error"),
            language="en",
            input_type=input_type,
        )

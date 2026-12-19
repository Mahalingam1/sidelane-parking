"""Localized message templates for English (en), Hindi (hi), and Marathi (mr)."""

from __future__ import annotations

SUPPORTED_LANGUAGES = ("en", "hi", "mr")

MESSAGES: dict[str, dict[str, str]] = {
    "en": {
        "welcome": (
            "👋 Welcome to ParkSaathi Nagpur!\n"
            "Find legal side-lane parking near Sitabuldi, Dharampeth & Sadar.\n\n"
            "Send any of these:\n"
            "📍 Your WhatsApp location pin\n"
            "💬 A landmark/area (e.g. Variety Square, Dharampeth, Sadar)\n"
            "🎙️ A voice note in English, Hindi, or Marathi"
        ),
        "header_nearest": "📍 Nearest parking:",
        "lane_line": "{idx}) {name} - {dist} m ({walk} min walk) - {status}, {updated}",
        "maps_line": "   Maps: {url}",
        "footer_reply": "Reply 1 if you parked, 2 if the lane was full.",
        "load_spread_note": "ℹ️ Busy right now — balanced across nearby lanes.",
        "status_FREE": "✅ Free",
        "status_LIKELY_FREE": "🟡 Likely free",
        "status_FULL": "🔴 Full",
        "status_UNKNOWN": "⚪ Unverified",
        "updated_just_now": "updated just now",
        "updated_min": "updated {m} min ago",
        "updated_hr": "updated {h} hr ago",
        "updated_hr_min": "updated {h}h {m}m ago",
        "no_match": (
            "🤔 I couldn't match that place. Please share your 📍 location pin "
            "or type a known area: Sitabuldi, Dharampeth, or Sadar."
        ),
        "no_lanes_nearby": (
            "😔 No pilot side-lane parking is mapped within 600 m of {place}.\n"
            "We currently cover Sitabuldi, Dharampeth, and Sadar — try sharing one of those areas."
        ),
        "your_location": "your location",
        "report_parked": (
            "🙏 Thanks! Marked a car parked at {lane}. "
            "That's one less car blocking the main street!"
        ),
        "report_full": (
            "👍 Got it! Marked {lane} as FULL so other drivers won't be sent there. "
            "Send your location or area name for another option."
        ),
        "report_no_session": (
            "ℹ️ I don't have a recent parking suggestion for you. "
            "Please share a 📍 location pin or area (Sitabuldi / Dharampeth / Sadar) first."
        ),
        "voice_heard": "🎙️ I heard: \"{text}\"",
        "voice_unavailable": (
            "🎙️ Voice transcription isn't available right now ({reason}). "
            "Please share your 📍 location pin or type an area: Sitabuldi, Dharampeth, or Sadar."
        ),
        "fallback_error": (
            "Sorry, I didn't understand that. Share a 📍 location pin or type "
            "Sitabuldi, Dharampeth, or Sadar (or reply 'hi' for help)."
        ),
    },
    "hi": {
        "welcome": (
            "👋 ParkSaathi Nagpur में आपका स्वागत है!\n"
            "सीताबर्डी, धरमपेठ और सदर के पास वैध साइड-लेन पार्किंग खोजें।\n\n"
            "आप इनमें से कुछ भी भेजें:\n"
            "📍 अपनी लोकेशन पिन\n"
            "💬 किसी जगह/इलाके का नाम (जैसे: वेरायटी चौक, धरमपेठ, सदर)\n"
            "🎙️ हिंदी, मराठी या अंग्रेज़ी में वॉइस नोट"
        ),
        "header_nearest": "📍 सबसे नज़दीकी पार्किंग:",
        "lane_line": "{idx}) {name} - {dist} मी ({walk} मिनट पैदल) - {status}, {updated}",
        "maps_line": "   मैप्स: {url}",
        "footer_reply": "पार्क करने पर 1 भेजें, लेन भरी हो तो 2 भेजें।",
        "load_spread_note": "ℹ️ अभी भीड़ है — पास की दूसरी खाली लेन ऊपर दिखाई हैं।",
        "status_FREE": "✅ खाली",
        "status_LIKELY_FREE": "🟡 शायद खाली",
        "status_FULL": "🔴 फुल",
        "status_UNKNOWN": "⚪ पुष्टि नहीं",
        "updated_just_now": "अभी अपडेट हुआ",
        "updated_min": "{m} मिनट पहले अपडेट",
        "updated_hr": "{h} घंटे पहले अपडेट",
        "updated_hr_min": "{h} घं {m} मि पहले अपडेट",
        "no_match": (
            "🤔 यह जगह नहीं मिली। कृपया अपनी 📍 लोकेशन पिन भेजें या इनमें से "
            "कोई इलाका लिखें: सीताबर्डी, धरमपेठ, या सदर।"
        ),
        "no_lanes_nearby": (
            "😔 {place} के 600 मीटर के अंदर अभी कोई पायलट पार्किंग लेन मैप नहीं है।\n"
            "अभी सीताबर्डी, धरमपेठ और सदर कवर किए जा रहे हैं।"
        ),
        "your_location": "आपकी लोकेशन",
        "report_parked": (
            "🙏 धन्यवाद! {lane} में पार्किंग दर्ज हो गई। "
            "मुख्य सड़क से एक और गाड़ी कम हुई!"
        ),
        "report_full": (
            "👍 ठीक है! {lane} को फुल मार्क कर दिया गया है ताकि दूसरों को वहाँ न भेजा जाए। "
            "दूसरी जगह के लिए लोकेशन या इलाके का नाम भेजें।"
        ),
        "report_no_session": (
            "ℹ️ हाल में कोई पार्किंग सुझाव नहीं मिला। पहले 📍 लोकेशन पिन या इलाका "
            "(सीताबर्डी / धरमपेठ / सदर) भेजें।"
        ),
        "voice_heard": "🎙️ मैंने सुना: \"{text}\"",
        "voice_unavailable": (
            "🎙️ अभी वॉइस नोट समझना उपलब्ध नहीं है ({reason})। "
            "कृपया 📍 लोकेशन पिन भेजें या सीताबर्डी, धरमपेठ, सदर लिखें।"
        ),
        "fallback_error": (
            "माफ़ करें, समझ नहीं आया। 📍 लोकेशन पिन भेजें या सीताबर्डी, धरमपेठ, सदर लिखें "
            "(मदद के लिए 'hi' लिखें)।"
        ),
    },
    "mr": {
        "welcome": (
            "👋 ParkSaathi Nagpur मध्ये आपले स्वागत आहे!\n"
            "सीताबर्डी, धरमपेठ आणि सदर जवळ कायदेशीर साइड-लेन पार्किंग शोधा.\n\n"
            "यापैकी काहीही पाठवा:\n"
            "📍 तुमची लोकेशन पिन\n"
            "💬 ठिकाण/भागाचे नाव (उदा. व्हरायटी चौक, धरमपेठ, सदर)\n"
            "🎙️ मराठी, हिंदी किंवा इंग्रजीत व्हॉइस नोट"
        ),
        "header_nearest": "📍 सर्वात जवळचे पार्किंग:",
        "lane_line": "{idx}) {name} - {dist} मी ({walk} मिनिटे चालत) - {status}, {updated}",
        "maps_line": "   मॅप्स: {url}",
        "footer_reply": "पार्क केले असल्यास 1 पाठवा, लेन भरली असल्यास 2 पाठवा.",
        "load_spread_note": "ℹ️ सध्या गर्दी आहे — जवळच्या इतर लेन वर दाखवल्या आहेत.",
        "status_FREE": "✅ मोकळे",
        "status_LIKELY_FREE": "🟡 शक्यतो मोकळे",
        "status_FULL": "🔴 भरलेले",
        "status_UNKNOWN": "⚪ खात्री नाही",
        "updated_just_now": "आत्ताच अपडेट केले",
        "updated_min": "{m} मिनिटांपूर्वी अपडेट",
        "updated_hr": "{h} तासापूर्वी अपडेट",
        "updated_hr_min": "{h} ता {m} मि आधी अपडेट",
        "no_match": (
            "🤔 हे ठिकाण सापडले नाही. कृपया तुमची 📍 लोकेशन पिन पाठवा किंवा "
            "सीताबर्डी, धरमपेठ, सदर यांपैकी नाव लिहा."
        ),
        "no_lanes_nearby": (
            "😔 {place} च्या 600 मीटरमध्ये सध्या कोणतीही पायलट पार्किंग लेन उपलब्ध नाही.\n"
            "सध्या सीताबर्डी, धरमपेठ आणि सदर परिसर उपलब्ध आहेत."
        ),
        "your_location": "तुमच्या लोकेशन",
        "report_parked": (
            "🙏 धन्यवाद! {lane} येथे पार्किंग नोंदवले आहे. "
            "मुख्य रस्त्यावरून अजून एक गाडी कमी झाली!"
        ),
        "report_full": (
            "👍 ठीक आहे! {lane} भरलेले म्हणून नोंदवले आहे, जेणेकरून इतरांना तिथे पाठवले जाणार नाही. "
            "दुसऱ्या पर्यायासाठी लोकेशन किंवा भागाचे नाव पाठवा."
        ),
        "report_no_session": (
            "ℹ️ नुकतेच कोणतेही पार्किंग सुचवलेले नाही. कृपया आधी 📍 लोकेशन पिन किंवा "
            "भाग (सीताबर्डी / धरमपेठ / सदर) पाठवा."
        ),
        "voice_heard": "🎙️ मला ऐकू आले: \"{text}\"",
        "voice_unavailable": (
            "🎙️ सध्या व्हॉइस नोट सेवा उपलब्ध नाही ({reason}). "
            "कृपया 📍 लोकेशन पिन पाठवा किंवा सीताबर्डी, धरमपेठ, सदर लिहा."
        ),
        "fallback_error": (
            "क्षमस्व, समजले नाही. 📍 लोकेशन पिन पाठवा किंवा सीताबर्डी, धरमपेठ, सदर लिहा "
            "(मदतीसाठी 'hi' पाठवा)."
        ),
    },
}


def t(lang: str, key: str, **kwargs: object) -> str:
    """Format a localized template string, defaulting safely to English."""
    bundle = MESSAGES.get(lang, MESSAGES["en"])
    template = bundle.get(key, MESSAGES["en"].get(key, ""))
    return template.format(**kwargs) if kwargs else template


def format_updated_ago(lang: str, minutes_ago: int) -> str:
    """Human-friendly 'updated X min ago' text in the target language."""
    minutes_ago = max(0, int(minutes_ago))
    if minutes_ago == 0:
        return t(lang, "updated_just_now")
    if minutes_ago < 60:
        return t(lang, "updated_min", m=minutes_ago)
    hours, rem = divmod(minutes_ago, 60)
    if rem == 0:
        return t(lang, "updated_hr", h=hours)
    return t(lang, "updated_hr_min", h=hours, m=rem)

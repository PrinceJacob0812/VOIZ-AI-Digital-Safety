"""Explainable, offline-first multilingual scam signal engine for VOIZ."""

from dataclasses import dataclass, asdict
from typing import Iterable
import re


@dataclass
class Signal:
    code: str
    label: str
    severity: int
    explanation: str
    advice: str


# English, Tamil and common Tanglish indicators.
# These are heuristic indicators, not a guarantee of fraud.

RULES = [
    (
        r"\b(otp|one time password|verification code)\b"
        r"|ஓடிபி|ஒடிபி|ஒரு முறை கடவுச்சொல்|சரிபார்ப்பு குறியீடு"
        r"|\botp\b.*(kek|soll|share|tell)",
        "OTP_REQUEST", "Request for an OTP", 5,
        "Legitimate support staff should not ask you to disclose an OTP.",
        "Do not share the code. End the call and contact the service through its official app or website."
    ),
    (
        r"\b(upi\s*pin|pin to receive|receive money.*pin)\b"
        r"|யு\s*பி\s*ஐ\s*பின்|யுபிஐ\s*பின்|யூபிஐ\s*பின்"
        r"|பின்\s*(கேட்க|கேக்க|சொல்ல|பகிர)"
        r"|\bupi\s*pin\b.*(kek|soll|share)"
        r"|\bpin\b.*(kekkuraanga|kekkuranga|kekranga)",
        "UPI_PIN", "UPI PIN request", 5,
        "A UPI PIN authorises a payment; it is not needed to receive money.",
        "Do not enter or share your UPI PIN to receive money. Cancel the request."
    ),
    (
        r"\b(password|banking password|cvv|card number)\b"
        r"|கடவுச்சொல்|ரகசிய எண்|அட்டை எண்",
        "SECRET_REQUEST", "Request for banking secrets", 5,
        "Requests to disclose passwords, CVV or full card details are a serious warning sign.",
        "Never disclose banking credentials. Contact your bank using its official contact details."
    ),
    (
        r"\b(screen share|remote access|anydesk|teamviewer|quick support)\b"
        r"|திரையைப் பகிர|திரை பகிர|ஸ்கிரீன் ஷேர்|ரிமோட் ஆக்சஸ்"
        r"|மொபைலை கட்டுப்படுத்த|போனை கட்டுப்படுத்த",
        "REMOTE_ACCESS", "Remote-access request", 5,
        "A stranger asking to control or view your phone can access sensitive information.",
        "Do not install remote-access apps or share your screen with an unknown caller."
    ),
    (
        r"\b(urgent|immediately|within 10 minutes|account will be blocked|suspend your account)\b"
        r"|உடனடியாக|உடனே|கணக்கு முடக்கப்படும்|கணக்கை முடக்குவோம்"
        r"|வங்கி கணக்கு முடக்க|கணக்கு செயலிழக்க",
        "URGENCY", "Pressure or urgency", 2,
        "Scammers often create urgency to stop people from checking a request.",
        "Pause. Verify the claim independently before taking action."
    ),
    (
        r"\b(prize|lottery|won a|claim your reward|processing fee)\b"
        r"|பரிசு|லாட்டரி|வெற்றி பெற்ற|பரிசு தொகை|பரிசு பெற"
        r"|பரிசு பெற.*கட்ட|பணம் கட்ட.*பரிசு",
        "PRIZE_BAIT", "Unexpected prize or fee", 3,
        "Unexpected prizes that require a fee or personal details may be fraudulent.",
        "Do not pay a fee or share personal information to claim an unexpected prize."
    ),
    (
        r"\b(kyc|update kyc|reactivate|verify your account)\b"
        r"|கேஒய்சி|கேஒய்|கேஒய்சி புதுப்பிக்க"
        r"|கணக்கை புதுப்பிக்க|கணக்கை மீண்டும் செயல்படுத்த",
        "KYC_BAIT", "Unsolicited KYC request", 3,
        "Unsolicited KYC links or calls can be used to steal identity or banking information.",
        "Open your bank's official app directly; do not follow links sent by an unknown person."
    ),
    (
        r"\b(click this link|bit\.ly|tinyurl|unknown link|suspicious link)\b"
        r"|இந்த லிங்கை கிளிக்|லிங்கை திற|சந்தேகமான இணைப்பு",
        "LINK_BAIT", "Suspicious link language", 2,
        "An unexpected link may lead to a fake login page or malicious website.",
        "Do not open the link. Verify the sender through a separate trusted channel."
    ),
    (
        r"\b(send money|transfer money|scan.*qr|collect request|payment request)\b"
        r"|பணம் அனுப்பு|பணம் அனுப்ப|பணம் செலுத்த"
        r"|க்யூஆர் ஸ்கேன்|க்யூஆர் கோடு ஸ்கேன்"
        r"|பணம் கேட்கிறார்கள்|பணம் கேட்குறாங்க",
        "PAYMENT_REQUEST", "Unexpected payment request", 2,
        "Unexpected payment or collect requests should be checked before approval.",
        "Check the recipient and amount carefully. Reject requests you did not initiate."
    ),
]


def normalize_text(text: str) -> str:
    """Normalize whitespace and case while preserving Unicode scripts."""
    return re.sub(r"\s+", " ", (text or "").strip().lower())


def detect_language_hint(text: str) -> str:
    """Lightweight language hint."""
    if re.search(r"[\u0B80-\u0BFF]", text or ""):
        return "ta"

    lowered = (text or "").lower()

    tanglish_tokens = (
        "enna", "sollunga", "panam", "anuppu",
        "venum", "kekkuraanga", "kekkuranga",
        "kekranga", "sollunga"
    )

    if any(token in lowered for token in tanglish_tokens):
        return "ta-mixed"

    return "en"


def find_signals(text: str) -> list[Signal]:
    """Find matching English, Tamil and Tanglish scam indicators."""
    normalized = normalize_text(text)

    found = []
    seen = set()

    for pattern, code, label, severity, explanation, advice in RULES:
        if re.search(pattern, normalized, flags=re.IGNORECASE):
            if code not in seen:
                found.append(
                    Signal(code, label, severity, explanation, advice)
                )
                seen.add(code)

    return found


def score_signals(signals: Iterable[Signal]) -> tuple[int, str]:
    """Calculate a capped risk score."""
    total = min(sum(item.severity for item in signals), 10)

    if total >= 5:
        return total, "HIGH"

    if total >= 2:
        return total, "SUSPICIOUS"

    return total, "LOW"


def build_response(language: str, level: str, signals: list[Signal]) -> str:
    """Generate a spoken safety response."""
    if language.startswith("ta"):
        if level == "HIGH":
            return (
                "அதிக ஆபத்து எச்சரிக்கை. "
                "OTP அல்லது UPI PIN பகிர வேண்டாம். "
                "அதிகாரப்பூர்வ வழியில் சரிபார்க்கவும்."
            )

        if level == "SUSPICIOUS":
            return (
                "கவனமாக இருங்கள். இந்த கோரிக்கையில் "
                "சந்தேகத்திற்குரிய அறிகுறிகள் உள்ளன. "
                "எந்த தகவலையும் பகிர்வதற்கு முன் சரிபார்க்கவும்."
            )

        return (
            "தெளிவான ஆபத்து அறிகுறிகள் கண்டறியப்படவில்லை. "
            "இருந்தாலும் தெரியாத கோரிக்கைகளை சரிபார்க்கவும்."
        )

    if level == "HIGH":
        return (
            "High risk warning. This request has serious scam indicators. "
            "Do not share your OTP, UPI PIN or banking password. "
            "Verify through an official channel."
        )

    if level == "SUSPICIOUS":
        return (
            "Be careful. This request has suspicious indicators. "
            "Pause and verify independently before sharing information "
            "or making a payment."
        )

    return (
        "No strong scam indicators were detected in the text provided. "
        "This does not prove it is safe. "
        "Verify unexpected requests independently."
    )


def analyze_text(text: str, language: str = "en") -> dict:
    """Analyze a user-provided description without external API calls."""
    clean = (text or "").strip()

    if len(clean) < 4:
        return {
            "ok": False,
            "error": "Please describe the call, message or payment request in a little more detail.",
        }

    if len(clean) > 3000:
        return {
            "ok": False,
            "error": "Please keep the description under 3,000 characters."
        }

    signals = find_signals(clean)
    score, level = score_signals(signals)

    if not signals:
        summary = (
            "No strong known warning phrase matched. "
            "This is not a safety guarantee."
        )
        advice = [
            "Do not share OTPs, PINs or passwords.",
            "Verify unexpected requests using an official channel."
        ]
    else:
        summary = "One or more warning signs matched common scam patterns."
        advice = list(dict.fromkeys(item.advice for item in signals))

    return {
        "ok": True,
        "risk_level": level,
        "score": score,
        "category": signals[0].label if signals else "No strong indicator matched",
        "summary": summary,
        "signals": [asdict(item) for item in signals],
        "recommendations": advice,
        "spoken_response": build_response(language, level, signals),
        "language_hint": detect_language_hint(clean),
        "disclaimer": (
            "Prototype guidance only. Automated analysis can be wrong; "
            "verify through official channels."
        ),
    }
import importlib
import logging
import re
import sys
from pathlib import Path

log = logging.getLogger(__name__)

ROOT_DIR = Path(__file__).resolve().parents[2]  # Project root containing the nlp/ folder

EVENT_TYPE_KEYWORDS = [
    ("Cyber Incident", ["cyber", "ransomware", "malware", "hack", "data breach"]),
    ("Labor Strike", ["strike", "labor action", "labour", "walkout", "union"]),
    ("Port Closure", ["port closure", "port closed", "port shut", "closure of the port", "port was closed"]),
    ("Port Congestion", ["congestion", "backlog", "queue", "waiting time"]),
    ("Power Disruption", ["power", "electricity", "blackout"]),
    ("Severe Weather", ["weather", "typhoon", "hurricane", "flood", "storm", "earthquake", "snow", "cyclone"]),
    ("Regulatory Change", ["regulat", "compliance", "tariff", "customs", "trade rule"]),
    ("Supplier Capacity Reduction", ["capacity", "reduced production", "production cut"]),
    ("Transport Disruption", ["transport", "corridor", "rail", "trucking", "freight", "route"]),
    ("Facility Outage", ["outage", "equipment failure", "shut down", "shutdown", "interrupted", "fire"]),
]

SEVERITY_KEYWORDS = [
    ("Critical", ["critical", "catastroph", "devastat"]),
    ("High", ["severe", "major", "serious", "significant", "extended"]),
    ("Low", ["minor", "slight", "brief", "short-term"]),
]


def _rules(text: str, known_cities: list[str]) -> dict:
    low = text.lower()
    event_type = next((t for t, words in EVENT_TYPE_KEYWORDS if any(w in low for w in words)), None)
    severity = next((s for s, words in SEVERITY_KEYWORDS if any(w in low for w in words)), "Medium")
    city = next((c for c in known_cities if re.search(rf"\b{re.escape(c.lower())}\b", low)), None)
    duration = None
    match = re.search(r"(\d+)\s*(day|days|week|weeks)\b", low)
    if match:
        duration = int(match.group(1)) * (7 if match.group(2).startswith("week") else 1)
    return {
        "event_type": event_type,
        "city": city,
        "severity": severity,
        "duration_estimate_days": duration,
        "method": "rules",
    }


def _prince_module(text: str) -> dict | None:
    """Call nlp/pipeline.py extract(text) if available; otherwise return None to fall back to rules."""
    try:
        if str(ROOT_DIR) not in sys.path:
            sys.path.insert(0, str(ROOT_DIR))
        module = importlib.import_module("nlp.pipeline")
        raw = module.extract(text)
    except Exception as exc:
        log.info("External NLP module unavailable (%s); using built-in rule extractor", type(exc).__name__)
        return None
    if not isinstance(raw, dict):
        return None
    aliases = {"type": "event_type", "location": "city", "duration_days": "duration_estimate_days"}
    fields = {aliases.get(k, k): v for k, v in raw.items()}
    return {
        "event_type": fields.get("event_type"),
        "city": fields.get("city"),
        "severity": fields.get("severity"),
        "duration_estimate_days": fields.get("duration_estimate_days"),
        "method": "nlp",
    }


def extract_event_fields(text: str, known_cities: list[str] | None = None) -> dict:
    return _prince_module(text) or _rules(text, known_cities or [])
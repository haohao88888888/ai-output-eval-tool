import copy
import re


MASK = "[REDACTED]"
SENSITIVE_KEYS = ("authorization", "token", "password", "secret", "api_key", "apikey")

PATTERNS = [
    re.compile(r"Bearer\s+[A-Za-z0-9._~+/=-]+", flags=re.IGNORECASE),
    re.compile(r"\b[\w.+-]+@[\w.-]+\.\w+\b"),
    re.compile(r"\b1[3-9]\d{9}\b"),
    re.compile(r"\b\d{17}[\dXx]\b"),
]


def is_sensitive_key(key):
    normalized = str(key).lower().replace("-", "_")
    return any(item in normalized for item in SENSITIVE_KEYS)


def redact_text(value):
    redacted = str(value)
    for pattern in PATTERNS:
        redacted = pattern.sub(MASK, redacted)
    return redacted


def redact_value(value, key=None):
    if is_sensitive_key(key or ""):
        return MASK

    if isinstance(value, dict):
        return {item_key: redact_value(item_value, item_key) for item_key, item_value in value.items()}

    if isinstance(value, list):
        return [redact_value(item) for item in value]

    if isinstance(value, str):
        return redact_text(value)

    return value


def redact_results(results):
    return redact_value(copy.deepcopy(results))

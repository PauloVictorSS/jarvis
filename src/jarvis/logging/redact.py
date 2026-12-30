"""Redact secrets and personal content before a value is logged."""

from collections.abc import Mapping

REDACTED = "[redacted]"
SECRET_KEY_MARKERS = (
    "token",
    "secret",
    "password",
    "passwd",
    "authorization",
    "api_key",
    "apikey",
    "database_url",
    "credential",
)
CONTENT_KEYS = frozenset(
    {
        "text",
        "note",
        "notes",
        "transcript",
        "content",
        "body",
        "prompt",
        "memory",
        "raw",
        "message_text",
        "user_text",
    }
)


def redact_value(key: str, value: object) -> tuple[object, bool]:
    normalized = key.strip().lower()
    if _is_secret_key(normalized):
        return REDACTED, True
    if normalized in CONTENT_KEYS:
        return {"length": _content_length(value), "category": "user_content"}, True
    if isinstance(value, Mapping):
        redacted, changed = redact_mapping(value)
        return redacted, changed
    if isinstance(value, list):
        items: list[object] = []
        changed = False
        for item in value:
            if isinstance(item, Mapping):
                redacted_item, item_changed = redact_mapping(item)
                items.append(redacted_item)
                changed = changed or item_changed
            else:
                items.append(item)
        return items, changed
    return value, False


def redact_mapping(payload: Mapping[str, object]) -> tuple[dict[str, object], bool]:
    redacted: dict[str, object] = {}
    changed = False
    for key, value in payload.items():
        redacted_value, value_changed = redact_value(str(key), value)
        redacted[str(key)] = redacted_value
        changed = changed or value_changed
    return redacted, changed


def _is_secret_key(normalized_key: str) -> bool:
    return any(marker in normalized_key for marker in SECRET_KEY_MARKERS)


def _content_length(value: object) -> int:
    if value is None:
        return 0
    if isinstance(value, str):
        return len(value)
    return len(str(value))

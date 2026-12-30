"""JSON logging to stdout and a rotating file under logs/."""

import json
import logging
from datetime import UTC, datetime
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any

from jarvis.logging.context import get_context
from jarvis.logging.events import REDACTION_APPLIED
from jarvis.logging.redact import redact_mapping

LOGGER_NAME = "jarvis"
DEFAULT_LOG_DIR = Path("logs")
DEFAULT_LOG_FILE = "jarvis.jsonl"
MAX_LOG_BYTES = 1_000_000
BACKUP_COUNT = 5


class JsonLogFormatter(logging.Formatter):
    def format(self, record: logging.LogRecord) -> str:
        payload: dict[str, Any] = {
            "timestamp": datetime.fromtimestamp(record.created, tz=UTC).isoformat(),
            "level": record.levelname,
            "event": getattr(record, "event", record.getMessage()),
            "component": getattr(record, "component", None),
            "request_id": getattr(record, "request_id", None),
            "conversation_id": getattr(record, "conversation_id", None),
            "turn_id": getattr(record, "turn_id", None),
            "logger": record.name,
        }
        extras = getattr(record, "fields", None)
        if isinstance(extras, dict):
            payload.update(extras)
        if record.exc_info:
            error_type = record.exc_info[0]
            payload["error_class"] = error_type.__name__ if error_type else "Exception"
        return json.dumps(payload, ensure_ascii=True, default=str)


def setup_logging(
    *,
    level: str = "INFO",
    log_dir: Path | None = None,
    stream: Any | None = None,
) -> Path:
    destination = (log_dir or DEFAULT_LOG_DIR) / DEFAULT_LOG_FILE
    destination.parent.mkdir(parents=True, exist_ok=True)

    logger = logging.getLogger(LOGGER_NAME)
    logger.setLevel(level.upper())
    logger.propagate = False
    reset_logging()

    formatter = JsonLogFormatter()
    stream_handler = logging.StreamHandler(stream)
    stream_handler.setFormatter(formatter)
    file_handler = RotatingFileHandler(
        destination,
        maxBytes=MAX_LOG_BYTES,
        backupCount=BACKUP_COUNT,
        encoding="utf-8",
    )
    file_handler.setFormatter(formatter)
    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)
    return destination


def reset_logging() -> None:
    logger = logging.getLogger(LOGGER_NAME)
    for handler in list(logger.handlers):
        logger.removeHandler(handler)
        handler.close()


def get_logger(component: str) -> logging.Logger:
    return logging.getLogger(f"{LOGGER_NAME}.{component}")


def log_event(
    logger: logging.Logger,
    event: str,
    *,
    level: int = logging.INFO,
    **fields: object,
) -> None:
    context = get_context()
    redacted_fields, changed = redact_mapping(fields)
    extra = {
        "event": event,
        "component": context["component"] or _component_from_logger(logger),
        "request_id": context["request_id"],
        "conversation_id": context["conversation_id"],
        "turn_id": context["turn_id"],
        "fields": redacted_fields,
    }
    logger.log(level, event, extra=extra)
    if changed:
        logger.log(
            logging.INFO,
            REDACTION_APPLIED,
            extra={
                **extra,
                "event": REDACTION_APPLIED,
                "fields": {"redacted_keys": sorted(_redacted_keys(fields, redacted_fields))},
            },
        )


def _component_from_logger(logger: logging.Logger) -> str:
    if logger.name.startswith(f"{LOGGER_NAME}."):
        return logger.name.split(".", maxsplit=1)[1]
    return logger.name


def _redacted_keys(original: dict[str, object], redacted: dict[str, object]) -> list[str]:
    return [key for key, value in original.items() if redacted.get(key) != value]

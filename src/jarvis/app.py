"""Composition root for the Jarvis process."""

import logging
import time
from uuid import uuid4

from jarvis.config import ConfigError, load_settings
from jarvis.logging import (
    CONFIG_LOADED,
    ERROR,
    PROCESS_START,
    REQUEST_FINISHED,
    REQUEST_RECEIVED,
    bind_context,
    get_logger,
    log_event,
    setup_logging,
)


def main() -> int:
    request_id = str(uuid4())
    started = time.perf_counter()
    setup_logging(level="INFO")
    logger = get_logger("app")

    with bind_context(request_id=request_id, component="app"):
        log_event(logger, PROCESS_START, outcome="started")
        log_event(logger, REQUEST_RECEIVED, input_kind="process_boot")
        try:
            settings = load_settings()
        except ConfigError as exc:
            log_event(
                logger,
                ERROR,
                level=logging.ERROR,
                error_class="ConfigError",
                outcome="failed",
            )
            log_event(
                logger,
                REQUEST_FINISHED,
                outcome="failed",
                duration_ms=_duration_ms(started),
            )
            print(exc)
            return 1

        setup_logging(level=settings.log_level)
        log_event(
            logger,
            CONFIG_LOADED,
            timezone=settings.timezone,
            language=settings.language,
            log_level=settings.log_level,
            outcome="ok",
        )
        log_event(
            logger,
            REQUEST_FINISHED,
            outcome="not_implemented",
            duration_ms=_duration_ms(started),
        )

    print("Jarvis loaded configuration.")
    print(f"Timezone: {settings.timezone}")
    print(f"Language: {settings.language}")
    print(f"Log level: {settings.log_level}")
    print(f"Request id: {request_id}")
    print("Jarvis is not fully implemented yet.")
    return 0


def _duration_ms(started: float) -> int:
    return int((time.perf_counter() - started) * 1000)

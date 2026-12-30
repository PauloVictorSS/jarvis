"""Stable structured-log event names."""

PROCESS_START = "process.start"
CONFIG_LOADED = "config.loaded"
REQUEST_RECEIVED = "request.received"
REQUEST_FINISHED = "request.finished"
ERROR = "error"
REDACTION_APPLIED = "redaction.applied"

EVENT_CATALOG = (
    PROCESS_START,
    CONFIG_LOADED,
    REQUEST_RECEIVED,
    REQUEST_FINISHED,
    ERROR,
    REDACTION_APPLIED,
)

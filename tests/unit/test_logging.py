"""Unit tests for structured logging, redaction, and correlation."""

import json
from collections.abc import Iterator
from pathlib import Path

import pytest

from jarvis.logging import bind_context, get_logger, log_event, reset_logging, setup_logging
from jarvis.logging.cli import main as logging_cli
from jarvis.logging.events import (
    CONFIG_LOADED,
    ERROR,
    PROCESS_START,
    REQUEST_FINISHED,
    REQUEST_RECEIVED,
)
from jarvis.logging.redact import REDACTED, redact_mapping


@pytest.fixture(autouse=True)
def clean_logging() -> Iterator[None]:
    reset_logging()
    yield
    reset_logging()


def _read_json_lines(path: Path) -> list[dict[str, object]]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]


def test_log_line_has_stable_json_shape(tmp_path: Path) -> None:
    log_file = setup_logging(level="INFO", log_dir=tmp_path)
    logger = get_logger("app")

    with bind_context(
        request_id="req-1", conversation_id="conv-1", turn_id="turn-1", component="app"
    ):
        log_event(logger, PROCESS_START, outcome="started")

    records = _read_json_lines(log_file)
    assert len(records) == 1
    record = records[0]
    assert record["event"] == PROCESS_START
    assert record["level"] == "INFO"
    assert record["component"] == "app"
    assert record["request_id"] == "req-1"
    assert record["conversation_id"] == "conv-1"
    assert record["turn_id"] == "turn-1"
    assert "timestamp" in record
    assert record["outcome"] == "started"


def test_correlation_fields_follow_bound_context(tmp_path: Path) -> None:
    log_file = setup_logging(log_dir=tmp_path)
    logger = get_logger("gateway")

    with bind_context(request_id="req-outer", component="gateway"):
        log_event(logger, REQUEST_RECEIVED, input_kind="text")
        with bind_context(turn_id="turn-2"):
            log_event(logger, REQUEST_FINISHED, outcome="ok", duration_ms=12)

    records = _read_json_lines(log_file)
    assert records[0]["request_id"] == "req-outer"
    assert records[0]["turn_id"] is None
    assert records[1]["request_id"] == "req-outer"
    assert records[1]["turn_id"] == "turn-2"


def test_secret_values_are_redacted_from_log_output(tmp_path: Path) -> None:
    secret = "super-secret-telegram-token"
    log_file = setup_logging(log_dir=tmp_path)
    logger = get_logger("app")

    log_event(logger, CONFIG_LOADED, telegram_bot_token=secret, outcome="ok")

    output = log_file.read_text(encoding="utf-8")
    assert secret not in output
    records = _read_json_lines(log_file)
    assert records[0]["telegram_bot_token"] == REDACTED
    assert any(record["event"] == "redaction.applied" for record in records)


def test_user_content_is_replaced_by_length(tmp_path: Path) -> None:
    note = "troquei o filtro da agua"
    log_file = setup_logging(log_dir=tmp_path)
    logger = get_logger("memory")

    log_event(logger, REQUEST_RECEIVED, text=note, transcript="amanha as nove")

    output = log_file.read_text(encoding="utf-8")
    assert note not in output
    assert "amanha as nove" not in output
    record = _read_json_lines(log_file)[0]
    transcript = record["transcript"]
    assert record["text"] == {"length": len(note), "category": "user_content"}
    assert isinstance(transcript, dict)
    assert transcript["category"] == "user_content"


def test_redact_mapping_covers_nested_database_url() -> None:
    redacted, changed = redact_mapping(
        {"database_url": "postgresql://jarvis:secret-db-password@localhost:5432/jarvis"}
    )

    assert changed is True
    assert redacted["database_url"] == REDACTED
    assert "secret-db-password" not in str(redacted)


def test_cli_filters_by_request_id_event_level_and_component(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = setup_logging(log_dir=tmp_path)
    logger = get_logger("app")
    with bind_context(request_id="req-keep", component="app"):
        log_event(logger, PROCESS_START, outcome="started")
        log_event(logger, CONFIG_LOADED, outcome="ok")
    with bind_context(request_id="req-drop", component="worker"):
        log_event(logger, PROCESS_START, outcome="started")

    exit_code = logging_cli(
        [
            "--file",
            str(log_file),
            "--request-id",
            "req-keep",
            "--event",
            CONFIG_LOADED,
            "--level",
            "INFO",
            "--component",
            "app",
        ]
    )
    captured = capsys.readouterr()

    assert exit_code == 0
    lines = [json.loads(line) for line in captured.out.splitlines() if line]
    assert len(lines) == 1
    assert lines[0]["request_id"] == "req-keep"
    assert lines[0]["event"] == CONFIG_LOADED


def test_cli_filters_by_time_window(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log_file = tmp_path / "jarvis.jsonl"
    log_file.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "timestamp": "2026-12-30T10:00:00+00:00",
                        "level": "INFO",
                        "event": PROCESS_START,
                        "component": "app",
                        "request_id": "req-old",
                    }
                ),
                json.dumps(
                    {
                        "timestamp": "2026-12-30T12:00:00+00:00",
                        "level": "INFO",
                        "event": PROCESS_START,
                        "component": "app",
                        "request_id": "req-new",
                    }
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    exit_code = logging_cli(
        [
            "--file",
            str(log_file),
            "--since",
            "2026-12-30T11:00:00+00:00",
            "--until",
            "2026-12-30T13:00:00+00:00",
        ]
    )
    captured = capsys.readouterr()

    assert exit_code == 0
    lines = [json.loads(line) for line in captured.out.splitlines() if line]
    assert [line["request_id"] for line in lines] == ["req-new"]


def _write_request_log(path: Path) -> None:
    path.write_text(
        "\n".join(
            [
                json.dumps(
                    {
                        "timestamp": "2026-12-30T10:00:00+00:00",
                        "level": "INFO",
                        "event": REQUEST_RECEIVED,
                        "component": "app",
                        "request_id": "req-old",
                    }
                ),
                json.dumps(
                    {
                        "timestamp": "2026-12-30T10:00:01+00:00",
                        "level": "INFO",
                        "event": REQUEST_FINISHED,
                        "component": "app",
                        "request_id": "req-old",
                        "outcome": "not_implemented",
                        "duration_ms": 11,
                    }
                ),
                json.dumps(
                    {
                        "timestamp": "2026-12-30T12:00:00+00:00",
                        "level": "INFO",
                        "event": REQUEST_RECEIVED,
                        "component": "app",
                        "request_id": "req-new",
                    }
                ),
                json.dumps(
                    {
                        "timestamp": "2026-12-30T12:00:01+00:00",
                        "level": "ERROR",
                        "event": ERROR,
                        "component": "app",
                        "request_id": "req-new",
                        "error_class": "ConfigError",
                        "outcome": "failed",
                    }
                ),
                json.dumps(
                    {
                        "timestamp": "2026-12-30T12:00:02+00:00",
                        "level": "INFO",
                        "event": REQUEST_FINISHED,
                        "component": "app",
                        "request_id": "req-new",
                        "outcome": "failed",
                        "duration_ms": 42,
                    }
                ),
            ]
        )
        + "\n",
        encoding="utf-8",
    )


def test_cli_lists_recent_requests_newest_first(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = tmp_path / "jarvis.jsonl"
    _write_request_log(log_file)

    exit_code = logging_cli(["--file", str(log_file), "--list-requests", "--limit", "20"])
    captured = capsys.readouterr()

    assert exit_code == 0
    lines = [json.loads(line) for line in captured.out.splitlines() if line]
    assert [line["request_id"] for line in lines] == ["req-new", "req-old"]
    newest = lines[0]
    assert newest["started_at"] == "2026-12-30T12:00:00+00:00"
    assert newest["finished_at"] == "2026-12-30T12:00:02+00:00"
    assert newest["duration_ms"] == 42
    assert newest["outcome"] == "failed"
    assert newest["had_error"] is True
    assert newest["error_class"] == "ConfigError"
    assert newest["component"] == "app"
    assert newest["event_count"] == 3
    assert lines[1]["had_error"] is False
    assert lines[1]["outcome"] == "not_implemented"


def test_cli_list_requests_honors_time_window_and_limit(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = tmp_path / "jarvis.jsonl"
    _write_request_log(log_file)

    exit_code = logging_cli(
        [
            "--file",
            str(log_file),
            "--list-requests",
            "--since",
            "2026-12-30T11:00:00+00:00",
            "--until",
            "2026-12-30T13:00:00+00:00",
            "--limit",
            "1",
        ]
    )
    captured = capsys.readouterr()

    assert exit_code == 0
    lines = [json.loads(line) for line in captured.out.splitlines() if line]
    assert [line["request_id"] for line in lines] == ["req-new"]
    assert lines[0]["duration_ms"] == 42


def test_cli_list_requests_keeps_full_summary_when_level_filters(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = tmp_path / "jarvis.jsonl"
    _write_request_log(log_file)

    exit_code = logging_cli(["--file", str(log_file), "--list-requests", "--level", "ERROR"])
    captured = capsys.readouterr()

    assert exit_code == 0
    lines = [json.loads(line) for line in captured.out.splitlines() if line]
    assert [line["request_id"] for line in lines] == ["req-new"]
    assert lines[0]["started_at"] == "2026-12-30T12:00:00+00:00"
    assert lines[0]["duration_ms"] == 42
    assert lines[0]["outcome"] == "failed"
    assert lines[0]["event_count"] == 3


def test_cli_list_requests_failed_only(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    log_file = tmp_path / "jarvis.jsonl"
    _write_request_log(log_file)

    exit_code = logging_cli(["--file", str(log_file), "--list-requests", "--failed-only"])
    captured = capsys.readouterr()

    assert exit_code == 0
    lines = [json.loads(line) for line in captured.out.splitlines() if line]
    assert [line["request_id"] for line in lines] == ["req-new"]


def test_cli_list_requests_omits_secrets_and_user_content(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = setup_logging(log_dir=tmp_path)
    logger = get_logger("app")
    secret = "super-secret-telegram-token"
    note = "troquei o filtro da agua"
    with bind_context(request_id="req-secret", component="app"):
        log_event(logger, REQUEST_RECEIVED, telegram_bot_token=secret, text=note)
        log_event(logger, REQUEST_FINISHED, outcome="ok", duration_ms=5)

    exit_code = logging_cli(["--file", str(log_file), "--list-requests"])
    captured = capsys.readouterr()

    assert exit_code == 0
    assert secret not in captured.out
    assert note not in captured.out
    summary = json.loads(captured.out.splitlines()[0])
    assert summary["request_id"] == "req-secret"
    assert summary["outcome"] == "ok"


def test_cli_returns_error_when_no_records_match(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    log_file = setup_logging(log_dir=tmp_path)
    log_event(get_logger("app"), PROCESS_START, outcome="started")

    exit_code = logging_cli(["--file", str(log_file), "--request-id", "missing"])
    captured = capsys.readouterr()

    assert exit_code == 1
    assert captured.out == ""

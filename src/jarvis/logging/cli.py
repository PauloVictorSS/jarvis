"""Filter JSON log files by time, level, event, component, and request_id."""

import argparse
import json
from collections.abc import Iterable, Sequence
from datetime import UTC, datetime
from pathlib import Path

from jarvis.logging.events import ERROR, REQUEST_FINISHED, REQUEST_RECEIVED
from jarvis.logging.setup import DEFAULT_LOG_DIR, DEFAULT_LOG_FILE

DEFAULT_REQUEST_LIMIT = 20
_EPOCH = datetime.min.replace(tzinfo=UTC)


def main(argv: Sequence[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    _validate_args(parser, args)
    paths = _resolve_paths(args.file, args.log_dir)
    if not paths:
        print("No log files found.")
        return 1

    records = _read_records(paths)
    matches = [
        record
        for record in records
        if _matches(
            record,
            since=args.since,
            until=args.until,
            level=args.level,
            event=args.event,
            component=args.component,
            request_id=args.request_id,
        )
    ]
    if args.list_requests:
        summaries = _summarize_requests(_records_for_matched_requests(records, matches))
        if args.failed_only:
            summaries = [summary for summary in summaries if summary["had_error"] is True]
        limit = args.limit if args.limit is not None else DEFAULT_REQUEST_LIMIT
        summaries = summaries[:limit]
        for summary in summaries:
            print(json.dumps(summary, ensure_ascii=True))
        return 0 if summaries else 1

    for record in matches:
        print(json.dumps(record, ensure_ascii=True))
    return 0 if matches else 1


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Inspect Jarvis JSON logs.")
    parser.add_argument("--file", type=Path, help="Single JSONL log file to read.")
    parser.add_argument(
        "--log-dir",
        type=Path,
        default=DEFAULT_LOG_DIR,
        help="Directory of JSONL logs when --file is omitted.",
    )
    parser.add_argument("--since", help="Inclusive ISO-8601 lower bound.")
    parser.add_argument("--until", help="Inclusive ISO-8601 upper bound.")
    parser.add_argument("--level", help="Exact log level, for example INFO.")
    parser.add_argument("--event", help="Exact event name.")
    parser.add_argument("--component", help="Exact component name.")
    parser.add_argument("--request-id", dest="request_id", help="Exact request_id.")
    parser.add_argument(
        "--list-requests",
        action="store_true",
        help="Print one summary line per request_id, newest first.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=None,
        help=(
            "Maximum request summaries to print. "
            f"Default with --list-requests: {DEFAULT_REQUEST_LIMIT}."
        ),
    )
    parser.add_argument(
        "--failed-only",
        action="store_true",
        help="With --list-requests, keep only requests that logged an error.",
    )
    return parser


def _validate_args(parser: argparse.ArgumentParser, args: argparse.Namespace) -> None:
    if args.limit is not None and not args.list_requests:
        parser.error("--limit requires --list-requests")
    if args.failed_only and not args.list_requests:
        parser.error("--failed-only requires --list-requests")
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be a positive integer")


def _resolve_paths(file_path: Path | None, log_dir: Path) -> list[Path]:
    if file_path is not None:
        return [file_path] if file_path.is_file() else []
    if not log_dir.is_dir():
        return []
    paths = sorted(log_dir.glob(f"{DEFAULT_LOG_FILE}*"))
    return [path for path in paths if path.is_file()]


def _read_records(paths: Iterable[Path]) -> list[dict[str, object]]:
    records: list[dict[str, object]] = []
    for path in paths:
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            payload = json.loads(line)
            if isinstance(payload, dict):
                records.append(payload)
    return records


def _matches(
    record: dict[str, object],
    *,
    since: str | None,
    until: str | None,
    level: str | None,
    event: str | None,
    component: str | None,
    request_id: str | None,
) -> bool:
    timestamp = _parse_timestamp(record.get("timestamp"))
    if since is not None:
        since_at = _parse_timestamp(since)
        if timestamp is None or since_at is None or timestamp < since_at:
            return False
    if until is not None:
        until_at = _parse_timestamp(until)
        if timestamp is None or until_at is None or timestamp > until_at:
            return False
    if level is not None and str(record.get("level", "")).upper() != level.upper():
        return False
    if event is not None and record.get("event") != event:
        return False
    if component is not None and record.get("component") != component:
        return False
    if request_id is not None:
        return record.get("request_id") == request_id
    return True


def _records_for_matched_requests(
    records: Sequence[dict[str, object]],
    matches: Sequence[dict[str, object]],
) -> list[dict[str, object]]:
    request_ids = {
        request_id for record in matches if (request_id := _request_id(record)) is not None
    }
    return [record for record in records if _request_id(record) in request_ids]


def _summarize_requests(records: Sequence[dict[str, object]]) -> list[dict[str, object]]:
    grouped: dict[str, list[dict[str, object]]] = {}
    for record in records:
        request_id = _request_id(record)
        if request_id is None:
            continue
        grouped.setdefault(request_id, []).append(record)

    summaries = [_summarize_one_request(request_id, items) for request_id, items in grouped.items()]
    summaries.sort(key=_summary_sort_key, reverse=True)
    return summaries


def _summarize_one_request(
    request_id: str, records: Sequence[dict[str, object]]
) -> dict[str, object]:
    ordered = sorted(records, key=_record_sort_key)
    started = _first_event(ordered, REQUEST_RECEIVED) or ordered[0]
    finished = _last_event(ordered, REQUEST_FINISHED)
    error = _last_error(ordered)
    return {
        "request_id": request_id,
        "started_at": started.get("timestamp"),
        "finished_at": finished.get("timestamp") if finished is not None else None,
        "duration_ms": finished.get("duration_ms") if finished is not None else None,
        "outcome": finished.get("outcome") if finished is not None else None,
        "had_error": error is not None,
        "error_class": error.get("error_class") if error is not None else None,
        "component": started.get("component"),
        "event_count": len(ordered),
    }


def _first_event(records: Sequence[dict[str, object]], event: str) -> dict[str, object] | None:
    for record in records:
        if record.get("event") == event:
            return record
    return None


def _last_event(records: Sequence[dict[str, object]], event: str) -> dict[str, object] | None:
    for record in reversed(records):
        if record.get("event") == event:
            return record
    return None


def _last_error(records: Sequence[dict[str, object]]) -> dict[str, object] | None:
    for record in reversed(records):
        if record.get("event") == ERROR or str(record.get("level", "")).upper() == "ERROR":
            return record
    return None


def _request_id(record: dict[str, object]) -> str | None:
    request_id = record.get("request_id")
    if isinstance(request_id, str) and request_id:
        return request_id
    return None


def _record_sort_key(record: dict[str, object]) -> tuple[datetime, str]:
    timestamp = _parse_timestamp(record.get("timestamp")) or _EPOCH
    return timestamp, str(record.get("event", ""))


def _summary_sort_key(summary: dict[str, object]) -> datetime:
    return _parse_timestamp(summary.get("started_at")) or _EPOCH


def _parse_timestamp(value: object) -> datetime | None:
    if not isinstance(value, str) or not value:
        return None
    normalized = value.replace("Z", "+00:00")
    try:
        parsed = datetime.fromisoformat(normalized)
    except ValueError:
        return None
    if parsed.tzinfo is None:
        return parsed.replace(tzinfo=UTC)
    return parsed

"""In-memory stub store for unit tests before the real persistence layer exists."""


class FakeStore:
    def __init__(self) -> None:
        self._records: dict[str, dict[str, object]] = {}

    def save(self, record_id: str, payload: dict[str, object]) -> dict[str, object]:
        stored = {"id": record_id, **payload, "active": payload.get("active", True)}
        self._records[record_id] = stored
        return dict(stored)

    def get(self, record_id: str) -> dict[str, object] | None:
        record = self._records.get(record_id)
        if record is None:
            return None
        return dict(record)

    def list_records(self, *, active_only: bool = False) -> list[dict[str, object]]:
        records = [dict(record) for record in self._records.values()]
        if active_only:
            return [record for record in records if record.get("active") is True]
        return records

    def deactivate(self, record_id: str) -> dict[str, object] | None:
        record = self._records.get(record_id)
        if record is None:
            return None
        record["active"] = False
        return dict(record)

    def delete(self, record_id: str) -> bool:
        return self._records.pop(record_id, None) is not None

"""Sequential id generator for tests that should not depend on random UUIDs."""


class SequentialIdGenerator:
    def __init__(self, prefix: str = "id") -> None:
        self._prefix = prefix
        self._next = 1

    def next_id(self) -> str:
        value = f"{self._prefix}-{self._next}"
        self._next += 1
        return value

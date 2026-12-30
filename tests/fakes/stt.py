"""Scripted speech-to-text fake. Default tests must not send audio to Groq."""


class FakeSTTError(Exception):
    """Raised when no transcript is available for the fake."""


class FakeSTT:
    def __init__(self, transcripts: list[str] | None = None) -> None:
        self._transcripts = list(transcripts or [])
        self.calls: list[tuple[int, str]] = []

    def transcribe(self, audio: bytes, *, language: str = "pt") -> str:
        self.calls.append((len(audio), language))
        if not self._transcripts:
            raise FakeSTTError("no scripted transcript remains")
        return self._transcripts.pop(0)

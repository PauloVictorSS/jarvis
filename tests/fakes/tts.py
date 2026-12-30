"""Scripted text-to-speech fake. Default tests must not call Google or Cartesia."""


class FakeTTS:
    def __init__(self) -> None:
        self.texts: list[str] = []

    def synthesize(self, text: str) -> bytes:
        self.texts.append(text)
        return f"fake-audio:{text}".encode()

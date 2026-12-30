"""Scripted LLM fake. Default tests must not call a real model."""


class FakeLLMError(Exception):
    """Raised when the fake is asked for a reply that was not scripted."""


class FakeLLM:
    def __init__(self, replies: list[str] | None = None) -> None:
        self._replies = list(replies or [])
        self.prompts: list[str] = []

    def complete(self, prompt: str) -> str:
        self.prompts.append(prompt)
        if not self._replies:
            raise FakeLLMError("no scripted LLM reply remains")
        return self._replies.pop(0)

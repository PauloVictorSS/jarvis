"""Deterministic fakes for default tests. These never call paid APIs."""

from fakes.clock import FakeClock
from fakes.embeddings import FakeEmbeddings
from fakes.ids import SequentialIdGenerator
from fakes.llm import FakeLLM
from fakes.store import FakeStore
from fakes.stt import FakeSTT
from fakes.telegram import FakeTelegramTransport
from fakes.tts import FakeTTS

__all__ = [
    "FakeClock",
    "FakeEmbeddings",
    "FakeLLM",
    "FakeSTT",
    "FakeStore",
    "FakeTTS",
    "FakeTelegramTransport",
    "SequentialIdGenerator",
]

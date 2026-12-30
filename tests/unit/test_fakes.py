"""Unit tests for the fake building blocks used by the default suite."""

from datetime import timedelta

import pytest

from fakes.clock import FakeClock
from fakes.embeddings import FakeEmbeddings
from fakes.ids import SequentialIdGenerator
from fakes.llm import FakeLLM, FakeLLMError
from fakes.store import FakeStore
from fakes.stt import FakeSTT, FakeSTTError
from fakes.telegram import FakeTelegramTransport
from fakes.tts import FakeTTS
from fixtures.messages import CLEAR_CAPTURE, ORDINARY_TALK


def test_fake_clock_stays_frozen_until_advanced() -> None:
    clock = FakeClock()
    first = clock.now()

    clock.advance(timedelta(hours=2))

    assert first.tzinfo is not None
    assert first.isoformat().startswith("2026-12-30T12:00:00")
    assert clock.now() - first == timedelta(hours=2)


def test_sequential_id_generator_is_deterministic() -> None:
    ids = SequentialIdGenerator(prefix="req")

    assert [ids.next_id(), ids.next_id()] == ["req-1", "req-2"]


def test_fake_store_saves_lists_deactivates_and_deletes() -> None:
    store = FakeStore()
    store.save("note-1", {"text_length": len(CLEAR_CAPTURE), "category": "note"})

    assert store.get("note-1") == {
        "id": "note-1",
        "text_length": len(CLEAR_CAPTURE),
        "category": "note",
        "active": True,
    }
    store.deactivate("note-1")
    assert store.list_records(active_only=True) == []
    assert store.delete("note-1") is True
    assert store.get("note-1") is None


def test_fake_llm_returns_scripted_replies_and_records_prompts() -> None:
    llm = FakeLLM(["anotado"])

    reply = llm.complete(CLEAR_CAPTURE)

    assert reply == "anotado"
    assert llm.prompts == [CLEAR_CAPTURE]
    with pytest.raises(FakeLLMError):
        llm.complete(ORDINARY_TALK)


def test_fake_embeddings_are_deterministic_and_normalized() -> None:
    embedder = FakeEmbeddings(dimensions=8)

    first = embedder.embed(CLEAR_CAPTURE)
    second = embedder.embed(CLEAR_CAPTURE)

    assert first == second
    assert len(first) == 8
    assert abs(sum(value * value for value in first) - 1.0) < 1e-9


def test_fake_stt_returns_scripted_transcripts() -> None:
    stt = FakeSTT([CLEAR_CAPTURE])

    transcript = stt.transcribe(b"ogg-bytes", language="pt")

    assert transcript == CLEAR_CAPTURE
    assert stt.calls == [(9, "pt")]
    with pytest.raises(FakeSTTError):
        stt.transcribe(b"more")


def test_fake_tts_records_text_and_returns_bytes() -> None:
    tts = FakeTTS()

    audio = tts.synthesize("anotado")

    assert audio == b"fake-audio:anotado"
    assert tts.texts == ["anotado"]


def test_fake_telegram_records_text_and_voice_without_a_token() -> None:
    telegram = FakeTelegramTransport()

    telegram.send_message(424242, "anotado")
    telegram.send_voice(424242, b"fake-audio")

    assert telegram.sent == [
        {"kind": "text", "chat_id": 424242, "text": "anotado"},
        {"kind": "voice", "chat_id": 424242, "audio_length": 10},
    ]

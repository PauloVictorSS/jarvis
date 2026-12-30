"""Correlation context for one request, job, or process boot."""

from collections.abc import Iterator
from contextlib import contextmanager
from contextvars import ContextVar, Token

_request_id: ContextVar[str | None] = ContextVar("request_id", default=None)
_conversation_id: ContextVar[str | None] = ContextVar("conversation_id", default=None)
_turn_id: ContextVar[str | None] = ContextVar("turn_id", default=None)
_component: ContextVar[str | None] = ContextVar("component", default=None)


def get_context() -> dict[str, str | None]:
    return {
        "request_id": _request_id.get(),
        "conversation_id": _conversation_id.get(),
        "turn_id": _turn_id.get(),
        "component": _component.get(),
    }


@contextmanager
def bind_context(
    *,
    request_id: str | None = None,
    conversation_id: str | None = None,
    turn_id: str | None = None,
    component: str | None = None,
) -> Iterator[None]:
    tokens: list[tuple[ContextVar[str | None], Token[str | None]]] = []
    if request_id is not None:
        tokens.append((_request_id, _request_id.set(request_id)))
    if conversation_id is not None:
        tokens.append((_conversation_id, _conversation_id.set(conversation_id)))
    if turn_id is not None:
        tokens.append((_turn_id, _turn_id.set(turn_id)))
    if component is not None:
        tokens.append((_component, _component.set(component)))
    try:
        yield
    finally:
        for variable, token in reversed(tokens):
            variable.reset(token)

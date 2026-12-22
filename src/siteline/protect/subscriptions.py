"""Protect's subscriptions: its messages, decoded as they arrive.

`api.subscriptions` opens one, over a WebSocket, and needs the `ws` extra
(`pip install 'siteline[ws]'`), as this module does. Each yields a
`Subscription`, or an `AsyncSubscription` on the async client: iterate it
for the messages, until Protect closes the session or you leave the `with`.

Example:
    with api.subscriptions.events() as events:
        for message in events:
            print(message.type, message.item.type)
"""

from collections.abc import AsyncIterator, Iterator
from typing import Literal

from httpx2.websockets import AsyncWebSocketSession, WebSocketDisconnect, WebSocketSession
from pydantic import TypeAdapter
from wsproto.events import BytesMessage, Event, TextMessage

__all__ = ["AsyncSubscription", "ModelKey", "Subscription"]

type ModelKey = Literal[
    "nvr",
    "camera",
    "chime",
    "light",
    "viewer",
    "speaker",
    "bridge",
    "sensor",
    "siren",
    "fob",
    "relay",
    "aiProcessor",
    "aiPort",
    "linkStation",
    "event",
    "externalArmProfile",
]
"""A kind of model `api.subscriptions.updates` can follow."""


def _data(event: Event) -> str | bytes | None:
    """Return a message's JSON, or `None` for an event that isn't a message."""
    if isinstance(event, TextMessage):
        return event.data
    if isinstance(event, BytesMessage):
        return bytes(event.data)
    return None


class Subscription[T]:
    """A subscription's messages, each decoded as `T` as it arrives.

    Iterating ends when Protect closes the session. A message that doesn't
    fit `T` raises `pydantic.ValidationError`.

    Attributes:
        session: The WebSocket session, for what iterating doesn't do, such
            as `ping()`.
    """

    def __init__(self, session: WebSocketSession, adapter: TypeAdapter[T]) -> None:
        self.session = session
        self._adapter = adapter

    def __iter__(self) -> Iterator[T]:
        while True:
            try:
                data = _data(self.session.receive())
            except WebSocketDisconnect:
                return
            if data is not None:
                yield self._adapter.validate_json(data)


class AsyncSubscription[T]:
    """The async version of `Subscription`: iterate it with `async for`.

    Attributes:
        session: The WebSocket session, for what iterating doesn't do, such
            as `ping()`.
    """

    def __init__(self, session: AsyncWebSocketSession, adapter: TypeAdapter[T]) -> None:
        self.session = session
        self._adapter = adapter

    async def __aiter__(self) -> AsyncIterator[T]:
        while True:
            try:
                data = _data(await self.session.receive())
            except WebSocketDisconnect:
                return
            if data is not None:
                yield self._adapter.validate_json(data)

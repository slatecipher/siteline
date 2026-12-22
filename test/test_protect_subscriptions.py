"""Protect's subscriptions: the handshake each sends, and its messages decoded.

No session opens: httpx2's `websocket` is replaced for each test by one that
records the call and plays back a list of frames, then disconnects.
"""

import json
from collections.abc import AsyncGenerator, Callable, Generator
from contextlib import asynccontextmanager, contextmanager
from typing import Any

import pytest
from httpx2 import AsyncClient, Client
from httpx2.websockets import WebSocketDisconnect
from wsproto.events import BytesMessage, Event, Ping, TextMessage

from siteline import ApiKey, AsyncUniFiProtect, UniFiProtect
from siteline.protect import models as m

type Example = Callable[[dict[str, Any]], Any]
type Opened = list[tuple[str, dict[str, Any]]]


class Session:
    """A session that plays back frames, then disconnects."""

    def __init__(self, frames: list[Event]) -> None:
        self.frames = list(frames)

    def receive(self) -> Event:
        if not self.frames:
            raise WebSocketDisconnect
        return self.frames.pop(0)


class AsyncSession(Session):
    async def receive(self) -> Event:  # type: ignore[override]  # pyright: ignore[reportIncompatibleMethodOverride]
        return Session.receive(self)


@pytest.fixture
def play(monkeypatch: pytest.MonkeyPatch) -> Callable[[list[Event]], Opened]:
    """Make sessions play back these frames; return the calls that open one."""

    def setup(frames: list[Event]) -> Opened:
        opened: Opened = []

        @contextmanager
        def websocket(self: object, url: object, **kwargs: Any) -> Generator[Session]:
            opened.append((str(url), kwargs))
            yield Session(frames)

        @asynccontextmanager
        async def async_websocket(self: object, url: object, **kwargs: Any) -> AsyncGenerator[AsyncSession]:
            opened.append((str(url), kwargs))
            yield AsyncSession(frames)

        monkeypatch.setattr(Client, "websocket", websocket)
        monkeypatch.setattr(AsyncClient, "websocket", async_websocket)
        return opened

    return setup


def frame(message: object) -> TextMessage:
    return TextMessage(data=json.dumps(message))


def schema(name: str) -> dict[str, Any]:
    return {"$ref": f"#/components/schemas/{name}"}


def api() -> UniFiProtect:
    return UniFiProtect.local("192.0.2.1", auth=ApiKey("key"))


def test_devices_decodes_one_device_and_several(
    play: Callable[[list[Event]], Opened], protect_example: Example
) -> None:
    one = protect_example(schema("deviceAdd"))
    several = {"type": "remove", "item": {"id": ["a1", "b2"], "modelKey": "camera"}}
    opened = play([frame(one), Ping(), frame(several)])
    with api() as client, client.subscriptions.devices() as devices:
        messages = list(devices)
    assert [type(message) for message in messages] == [m.DeviceAdd, m.DevicesBulkRemove]
    # Relative to the client's base URL, `/proxy/protect/integration/v1`.
    assert [url for url, _ in opened] == ["/subscribe/devices"]


def test_events_decodes_an_event_sent_as_bytes(play: Callable[[list[Event]], Opened], protect_example: Example) -> None:
    message = protect_example(schema("eventAdd"))
    play([BytesMessage(data=json.dumps(message).encode())])
    with api() as client, client.subscriptions.events() as events:
        [event] = list(events)
    assert isinstance(event, m.EventAdd)
    assert event.item.type == message["item"]["type"]


@pytest.mark.parametrize(
    ("message", "kind"),
    [
        ("deviceUpdate", m.DeviceUpdate),
        ("eventUpdate", m.EventUpdate),
        ("integrationExternalArmProfileRemove", m.IntegrationExternalArmProfileRemove),
    ],
)
def test_updates_tells_kinds_apart_by_the_items_model_key(
    message: str, kind: type, play: Callable[[list[Event]], Opened], protect_example: Example
) -> None:
    # Each kind's messages share the `type` tags: an event decoded as a device
    # would be a device siteline doesn't know.
    opened = play([frame(protect_example(schema(message)))])
    with api() as client, client.subscriptions.updates("camera", "event", "externalArmProfile") as updates:
        [update] = list(updates)
    assert type(update) is kind
    [(url, kwargs)] = opened
    assert url == "/subscribe/updates"
    # A list is sent as a repeated key, which the spec allows.
    assert kwargs["params"] == {"modelKeys": ["camera", "event", "externalArmProfile"]}


def test_updates_needs_a_model_key() -> None:
    with api() as client, pytest.raises(ValueError, match="model_keys"), client.subscriptions.updates():
        pass


@pytest.mark.anyio
async def test_async_subscriptions(play: Callable[[list[Event]], Opened], protect_example: Example) -> None:
    devices_opened = play([frame(protect_example(schema("deviceAdd")))])
    async with AsyncUniFiProtect.local("192.0.2.1", auth=ApiKey("key")) as client:
        async with client.subscriptions.devices() as devices:
            assert [type(message) async for message in devices] == [m.DeviceAdd]
        events_opened = play([frame(protect_example(schema("eventAdd")))])
        async with client.subscriptions.events() as events:
            assert [type(message) async for message in events] == [m.EventAdd]
        updates_opened = play([frame(protect_example(schema("eventUpdate")))])
        async with client.subscriptions.updates("event") as updates:
            assert [type(message) async for message in updates] == [m.EventUpdate]
    assert [url for url, _ in devices_opened + events_opened + updates_opened] == [
        "/subscribe/devices",
        "/subscribe/events",
        "/subscribe/updates",
    ]

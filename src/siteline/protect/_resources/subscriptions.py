"""Subscriptions: Protect's changes and events as they happen."""

from collections.abc import AsyncGenerator, Generator
from contextlib import asynccontextmanager, contextmanager
from typing import Annotated

from clientx import AsyncResource, Query, Resource, method
from httpx2.websockets import AsyncWebSocketSession, WebSocketSession
from pydantic import TypeAdapter

from siteline.protect.models import DeviceEvent, EventChange, UpdateMessage
from siteline.protect.subscriptions import AsyncSubscription, ModelKey, Subscription

type _ModelKeys = Annotated[list[ModelKey], Query(alias="modelKeys", min_length=1)]

_DEVICES: TypeAdapter[DeviceEvent] = TypeAdapter(DeviceEvent)
_EVENTS: TypeAdapter[EventChange] = TypeAdapter(EventChange)
_UPDATES: TypeAdapter[UpdateMessage] = TypeAdapter(UpdateMessage)


class Subscriptions(Resource, prefix="/subscribe", tags=["subscriptions"]):
    """Protect's changes and events as they happen, over WebSockets.

    Not AI tools: a subscription runs until it's closed. Needs the `ws` extra.
    """

    # The sessions themselves; the methods below decode their messages.
    @method.websocket("/devices")
    def _devices(self) -> WebSocketSession: ...

    @method.websocket("/events")
    def _events(self) -> WebSocketSession: ...

    @method.websocket("/updates")
    def _updates(self, model_keys: _ModelKeys) -> WebSocketSession: ...

    @contextmanager
    def devices(self) -> Generator[Subscription[DeviceEvent]]:
        """Follow every device's changes: each one added, updated or removed.

        An update holds only the fields that changed, with the device's `id`
        and `modelKey`. A message about several devices at once has a list
        of IDs in its item's `id`.
        """
        with self._devices() as session:
            yield Subscription(session, _DEVICES)

    @contextmanager
    def events(self) -> Generator[Subscription[EventChange]]:
        """Follow Protect's events, such as motion, rings or smart detections.

        Each is sent when it starts (`add`) and as it changes (`update`),
        such as when it ends.
        """
        with self._events() as session:
            yield Subscription(session, _EVENTS)

    @contextmanager
    def updates(self, *model_keys: ModelKey) -> Generator[Subscription[UpdateMessage]]:
        """Follow the changes to the kinds of model named, such as `camera`.

        Devices, events (`event`, added or updated, never removed) and
        external arm profiles (`externalArmProfile`), in one session. Each
        message is decoded by its item's `modelKey`.

        Args:
            *model_keys: The kinds to follow, at least one.
        """
        with self._updates(list(model_keys)) as session:
            yield Subscription(session, _UPDATES)


class AsyncSubscriptions(AsyncResource, prefix="/subscribe", tags=["subscriptions"]):
    """Protect's changes and events as they happen, over WebSockets.

    Not AI tools: a subscription runs until it's closed. Needs the `ws` extra.
    """

    # The sessions themselves; the methods below decode their messages.
    @method.websocket("/devices")
    async def _devices(self) -> AsyncWebSocketSession: ...

    @method.websocket("/events")
    async def _events(self) -> AsyncWebSocketSession: ...

    @method.websocket("/updates")
    async def _updates(self, model_keys: _ModelKeys) -> AsyncWebSocketSession: ...

    @asynccontextmanager
    async def devices(self) -> AsyncGenerator[AsyncSubscription[DeviceEvent]]:
        """Follow every device's changes: each one added, updated or removed.

        An update holds only the fields that changed, with the device's `id`
        and `modelKey`. A message about several devices at once has a list
        of IDs in its item's `id`.
        """
        async with self._devices() as session:
            yield AsyncSubscription(session, _DEVICES)

    @asynccontextmanager
    async def events(self) -> AsyncGenerator[AsyncSubscription[EventChange]]:
        """Follow Protect's events, such as motion, rings or smart detections.

        Each is sent when it starts (`add`) and as it changes (`update`),
        such as when it ends.
        """
        async with self._events() as session:
            yield AsyncSubscription(session, _EVENTS)

    @asynccontextmanager
    async def updates(self, *model_keys: ModelKey) -> AsyncGenerator[AsyncSubscription[UpdateMessage]]:
        """Follow the changes to the kinds of model named, such as `camera`.

        Devices, events (`event`, added or updated, never removed) and
        external arm profiles (`externalArmProfile`), in one session. Each
        message is decoded by its item's `modelKey`.

        Args:
            *model_keys: The kinds to follow, at least one.
        """
        async with self._updates(list(model_keys)) as session:
            yield AsyncSubscription(session, _UPDATES)

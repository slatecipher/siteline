"""The messages of `/subscribe/updates`, by the model that changed."""

from typing import Annotated, cast

from pydantic import Discriminator, Tag

from siteline.protect.models._subscriptions import DeviceEvent, EventChange, ExternalArmProfileChange

__all__ = ["UpdateMessage"]

# The kind of model each `modelKey` names; any other key is a device's.
_KINDS = {"event": "event", "externalArmProfile": "arm_profile"}


def _changed(message: object) -> str:
    """Return the kind of model a message is about, from its item's `modelKey`.

    Device, event and arm profile messages share their `type` tags (`add`,
    `update`, `remove`), and a device's union is open, so an event would
    decode as a device it doesn't know: only the item tells them apart.
    """
    item = _field(message, "item", "item")
    key = _field(item, "modelKey", "model_key")
    return _KINDS.get(key, "device") if isinstance(key, str) else "device"


def _field(value: object, key: str, name: str) -> object:
    """Return a JSON object's `key`, or a model's field `name`, or `None`."""
    if isinstance(value, dict):
        return cast("dict[str, object]", value).get(key)
    return getattr(value, name, None)


type UpdateMessage = Annotated[
    Annotated[DeviceEvent, Tag("device")]
    | Annotated[EventChange, Tag("event")]
    | Annotated[ExternalArmProfileChange, Tag("arm_profile")],
    Discriminator(_changed),
]
"""A message of `/subscribe/updates`: a device, event or external arm profile
that was added, updated or removed, by its item's `modelKey`."""

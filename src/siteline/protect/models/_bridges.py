# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `bridges` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "Bridge",
    "BridgePatch",
]


class Bridge(ApiModel):
    """Bridge"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["bridge"], Field(alias="modelKey", description="The model key of the bridge")] = (
        "bridge"
    )
    clients: Annotated[list[str], Field(description="Array of IoT devices mac that bridge is reserving for")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of bridge")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    max_clients: Annotated[
        float,
        Field(
            alias="maxClients",
            description="The max acceptable client number of a V2 bridge. V1 bridge does not support this feature.",
        ),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")]
    platform: Annotated[str | None, Field(description="The bridge platform")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class BridgePatch(ApiModel):
    """Bridge patch"""

    name: Annotated[str | None, Field(description="The name of the device.")] = None

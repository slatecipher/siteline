# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `sirens` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.protect.models._common import WirelessConnectionState

__all__ = [
    "Siren",
    "SirenLedSettingsExternal",
    "SirenPatch",
    "SirenPlay",
    "SirenSoundTest",
    "SirenStatus",
]


class Siren(ApiModel):
    """Siren"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["siren"], Field(alias="modelKey", description="The model key of the siren")] = "siren"
    connection_type: Annotated[
        Literal["ucp4", "lora"] | str, Field(alias="connectionType", description="The connection type of the siren.")
    ]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of siren")]
    led_settings: Annotated[SirenLedSettingsExternal, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    siren_status: Annotated[SirenStatus, Field(alias="sirenStatus")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    volume: Annotated[int, Field(description="Volume: a number from 1-100.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class SirenLedSettingsExternal(ApiModel):
    """Status LED settings."""

    is_enabled: Annotated[bool, Field(alias="isEnabled", description="Enable status LED.")]


class SirenPatch(ApiModel):
    """Siren patch"""

    led_settings: Annotated[SirenLedSettingsExternal | None, Field(alias="ledSettings")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    volume: Annotated[int | None, Field(description="Volume: a number from 1-100.")] = None


class SirenPlay(ApiModel):
    """Siren play"""

    duration: Annotated[
        Literal[5, 10, 20, 30] | int | None,
        Field(description="Duration of the siren activation in seconds. Defaults to 5 seconds."),
    ] = None


class SirenSoundTest(ApiModel):
    """Siren sound test"""

    volume: Annotated[
        int | None,
        Field(description="The volume for testing the siren sound. Defaults to the configured device volume."),
    ] = None


class SirenStatus(ApiModel):
    """Status of the siren"""

    activated_at: Annotated[
        float | None, Field(alias="activatedAt", description="Timestamp when the siren was activated.")
    ]
    duration: Annotated[
        Literal[5000, 10000, 20000, 30000] | int | None,
        Field(description="Duration of the siren activation in milliseconds."),
    ]
    is_active: Annotated[bool, Field(alias="isActive", description="Whether the siren is active.")]

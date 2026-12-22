# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `relays` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.protect.models._common import WirelessConnectionState

__all__ = [
    "Relay",
    "RelayInput",
    "RelayLedSettings",
    "RelayOutput",
    "RelayOutputActivation",
    "RelayPatch",
    "RelayPatchLedSettings",
]


class Relay(ApiModel):
    """Relay"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["relay"], Field(alias="modelKey", description="The model key of the relay")] = "relay"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of relay")]
    inputs: list[RelayInput]
    led_settings: Annotated[RelayLedSettings, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    outputs: list[RelayOutput]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class RelayInput(ApiModel):
    """Relay input channels."""

    action_output_id: Annotated[
        float | None, Field(alias="actionOutputId", description="The index of the output to control when triggered.")
    ]
    action_trigger: Annotated[
        Literal["switchedOn", "switchedOff"] | str | None,
        Field(alias="actionTrigger", description="The trigger event that activates the action."),
    ]
    action_type: Annotated[
        Literal["setOutputOn", "setOutputOff", "toggleOutput", "followInput"] | str | None,
        Field(alias="actionType", description="The type of action to perform when triggered."),
    ]
    id: Annotated[float, Field(description="The channel index of the relay input.")]
    name: Annotated[str | None, Field(description="User-friendly name for this relay input.")]
    state: Annotated[Literal["on", "off"] | str | None, Field(description="The current state of the relay input.")]


class RelayLedSettings(ApiModel):
    """Status LED settings."""

    is_enabled: Annotated[bool, Field(alias="isEnabled", description="Enable status LED.")]


class RelayOutput(ApiModel):
    """Relay output channels."""

    delay: Annotated[
        float | None,
        Field(description="Server-side delay in milliseconds before activation (0 = no delay, null = use default)."),
    ]
    id: Annotated[float, Field(description="The channel index of the relay output.")]
    name: Annotated[str | None, Field(description="User-friendly name for this relay output.")]
    pulse_duration: Annotated[
        float | None,
        Field(
            alias="pulseDuration",
            description="Auto-off duration in milliseconds (0 = permanent on until manually turned off, null = use default).",
        ),
    ]
    reboot_state: Annotated[
        Literal["restore", "on", "off"] | str,
        Field(
            alias="rebootState", description="The state the relay output should be set to after a reboot/power cycle."
        ),
    ]
    state: Annotated[
        Literal["on", "off", "offOtp"] | str | None, Field(description="The current state of the relay output.")
    ]
    type: Annotated[
        Literal["garageDoor", "gate", "valve", "siren", "custom"] | str | None,
        Field(description="The type of device connected to this relay output."),
    ]


class RelayOutputActivation(ApiModel):
    """Relay output activation"""

    pulse_duration: Annotated[
        int | None,
        Field(
            alias="pulseDuration",
            description='Auto-off duration in milliseconds (only applies when state is "on"). If greater than 0, the output auto-turns off after the specified duration.',
        ),
    ] = None
    state: Annotated[
        Literal["on", "off"] | str | None,
        Field(description="Desired output state. If omitted, toggles the current state."),
    ] = None


class RelayPatch(ApiModel):
    """Relay patch"""

    led_settings: Annotated[
        RelayPatchLedSettings | None, Field(alias="ledSettings", description="Status LED settings.")
    ] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None


class RelayPatchLedSettings(ApiModel):
    """Status LED settings."""

    is_enabled: Annotated[bool | None, Field(alias="isEnabled", description="Enable status LED.")] = None

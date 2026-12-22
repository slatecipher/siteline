# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `nvrs` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "DoorbellSettings",
    "DoorbellSettingsCustomImages",
    "Nvr",
    "NvrArmMode",
    "NvrFeatureFlags",
]


class DoorbellSettings(ApiModel):
    """Doorbell settings"""

    custom_images: Annotated[
        list[DoorbellSettingsCustomImages] | None,
        Field(alias="customImages", description="A list of custom doorbell images for client preview."),
    ] = None
    custom_messages: Annotated[
        list[str] | None, Field(alias="customMessages", description="A list of custom doorbell messages.")
    ] = None
    default_message_reset_timeout_ms: Annotated[
        float | None,
        Field(
            alias="defaultMessageResetTimeoutMs",
            description="Default timeout for resetting LCD screen to the default message.",
        ),
    ] = None
    default_message_text: Annotated[
        str | None, Field(alias="defaultMessageText", description="Default text to display on the LCD screen.")
    ] = None


class DoorbellSettingsCustomImages(ApiModel):
    """Doorbell settings custom images"""

    preview: str
    sprite: str


class Nvr(ApiModel):
    """NVR"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["nvr"], Field(alias="modelKey", description="The model key of the nvr")] = "nvr"
    arm_mode: Annotated[NvrArmMode, Field(alias="armMode")]
    doorbell_settings: Annotated[DoorbellSettings, Field(alias="doorbellSettings")]
    feature_flags: Annotated[NvrFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="GUID of the NVR")]
    id: Annotated[str, Field(description="The primary key of nvr")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    type: Annotated[str, Field(description="The NVR model name.")]


class NvrArmMode(ApiModel):
    """Local Alarm Manager profile arm state. Use this when `nvr.featureFlags.useExternalAlarmManager` is false. When it is true, retrieve External Alarm Manager profile state from `GET /integration/v1/external/arm-profiles`."""

    arm_profile_id: Annotated[
        str | None, Field(alias="armProfileId", description="Which arm profile is currently selected.")
    ]
    armed_at: Annotated[
        float | None,
        Field(alias="armedAt", description="Unix timestamp in milliseconds when the profile became armed."),
    ]
    breach_detected_at: Annotated[
        float | None,
        Field(alias="breachDetectedAt", description="Unix timestamp in milliseconds when a breach was detected."),
    ]
    breach_event_count: Annotated[
        float, Field(alias="breachEventCount", description="Number of breach events detected.")
    ]
    breach_event_id: Annotated[str | None, Field(alias="breachEventId", description="Event ID of the breach.")]
    breach_trigger_event_id: Annotated[
        str | None, Field(alias="breachTriggerEventId", description="Event ID of the breach trigger.")
    ]
    status: Annotated[
        Literal["arming", "armed", "breach", "disabled"] | str,
        Field(description="Current arm status: armed, arming, breach, or disabled."),
    ]
    will_be_armed_at: Annotated[
        float | None,
        Field(
            alias="willBeArmedAt",
            description="Unix timestamp in milliseconds when an arming profile will become armed.",
        ),
    ]


class NvrFeatureFlags(ApiModel):
    """Feature flags."""

    use_external_alarm_manager: Annotated[
        bool,
        Field(
            alias="useExternalAlarmManager",
            description="Whether UniFi OS runs the external Alarm Manager instead of Protect. When false, Protect runs the local Alarm Manager; when true, UniFi OS runs the external Alarm Manager.",
        ),
    ]

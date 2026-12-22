# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `cameras` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, Redacted, tag_of

__all__ = [
    "Camera",
    "CameraFeatureFlags",
    "CameraPatch",
    "CameraPatchLedSettings",
    "CameraPatchOsdSettings",
    "CameraPatchSmartDetectSettings",
    "CreatedRtspsStreams",
    "ExistingRtspsStreams",
    "LcdMessage",
    "LcdMessageCustomMessage",
    "LcdMessageDoNotDisturb",
    "LcdMessageImage",
    "LcdMessageLeavePackageAtDoor",
    "LcdMessageUnion",
    "LedSettings",
    "OsdSettings",
    "OtherLcdMessage",
    "RtspsStreamsCreate",
    "SmartDetectSettings",
    "TalkbackSession",
]


class Camera(ApiModel):
    """Camera"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["camera"], Field(alias="modelKey", description="The model key of the camera")] = (
        "camera"
    )
    active_patrol_slot: Annotated[
        float | None,
        Field(
            alias="activePatrolSlot",
            description="The slot number (0-4) of the patrol that is currently running, or null if no patrol is running",
        ),
    ]
    feature_flags: Annotated[CameraFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    has_package_camera: Annotated[
        bool, Field(alias="hasPackageCamera", description="Whether the camera has a package camera.")
    ]
    hdr_type: Annotated[
        Literal["auto", "on", "off"] | str, Field(alias="hdrType", description="High Dynamic Range (HDR) mode setting.")
    ]
    id: Annotated[str, Field(description="The primary key of camera")]
    is_mic_enabled: Annotated[
        bool, Field(alias="isMicEnabled", description="Whether or not the microphone on camera is enabled")
    ]
    lcd_message: Annotated[LcdMessageUnion, Field(alias="lcdMessage")]
    led_settings: Annotated[LedSettings, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    mic_volume: Annotated[float, Field(alias="micVolume", description="Mic volume: a number from 0-100.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    osd_settings: Annotated[OsdSettings, Field(alias="osdSettings")]
    smart_detect_settings: Annotated[SmartDetectSettings, Field(alias="smartDetectSettings")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    video_mode: Annotated[
        Literal["default", "highFps", "sport", "slowShutter", "lprReflex", "lprNoneReflex", "antiFlicker"] | str,
        Field(alias="videoMode", description="Current video mode of the camera"),
    ]


class CameraFeatureFlags(ApiModel):
    """Camera feature flags"""

    has_hdr: Annotated[bool, Field(alias="hasHdr", description="Whether the camera supports High Dynamic Range mode")]
    has_led_status: Annotated[bool, Field(alias="hasLedStatus", description="Whether the camera has LED status")]
    has_mic: Annotated[bool, Field(alias="hasMic", description="Whether the camera has a microphone")]
    has_speaker: Annotated[
        bool, Field(alias="hasSpeaker", description="Whether the camera has a speaker to support talkback")
    ]
    smart_detect_audio_types: Annotated[
        list[
            Literal[
                "alrmSmoke",
                "alrmCmonx",
                "alrmSiren",
                "alrmBabyCry",
                "alrmSpeak",
                "alrmBark",
                "alrmBurglar",
                "alrmCarHorn",
                "alrmGlassBreak",
            ]
            | str
        ],
        Field(alias="smartDetectAudioTypes", description="What smart detection audio types do the camera support."),
    ]
    smart_detect_types: Annotated[
        list[Literal["person", "vehicle", "package", "licensePlate", "face", "animal"] | str],
        Field(alias="smartDetectTypes", description="What smart detection object types do the camera support."),
    ]
    support_full_hd_snapshot: Annotated[
        bool,
        Field(
            alias="supportFullHdSnapshot", description="Whether camera support full HD or higher resolution snapshot"
        ),
    ]
    video_modes: Annotated[
        list[
            Literal[
                "default", "highFps", "homekit", "sport", "slowShutter", "lprReflex", "lprNoneReflex", "antiFlicker"
            ]
            | str
        ],
        Field(alias="videoModes", description="A list of supported video modes by the camera"),
    ]


class CameraPatch(ApiModel):
    """Camera patch"""

    hdr_type: Annotated[
        Literal["auto", "on", "off"] | str | None,
        Field(alias="hdrType", description="High Dynamic Range (HDR) mode setting."),
    ] = None
    lcd_message: Annotated[
        LcdMessage | None,
        Field(
            alias="lcdMessage",
            description="Message that's set on the LCD screen (for doorbells and/or other devices with LCD screens). To upload image assets for the LCD screen, use the `/files/{fileType}` endpoint.",
        ),
    ] = None
    led_settings: Annotated[CameraPatchLedSettings | None, Field(alias="ledSettings", description="LED settings.")] = (
        None
    )
    mic_volume: Annotated[float | None, Field(alias="micVolume")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    osd_settings: Annotated[
        CameraPatchOsdSettings | None, Field(alias="osdSettings", description="On Screen Display settings.")
    ] = None
    smart_detect_settings: Annotated[
        CameraPatchSmartDetectSettings | None,
        Field(alias="smartDetectSettings", description="Smart detection settings for the camera."),
    ] = None
    video_mode: Annotated[
        Literal["default", "highFps", "sport", "slowShutter", "lprReflex", "lprNoneReflex", "antiFlicker"] | str | None,
        Field(alias="videoMode", description="Current video mode of the camera"),
    ] = None


class CameraPatchLedSettings(ApiModel):
    """LED settings."""

    flood_led: Annotated[
        bool | None, Field(alias="floodLed", description="Indicates whether the flood LED is enabled.")
    ] = None
    is_enabled: Annotated[
        bool | None, Field(alias="isEnabled", description="Indicates whether the status LED is enabled.")
    ] = None
    welcome_led: Annotated[
        bool | None, Field(alias="welcomeLed", description="Indicates whether the welcome LED is enabled.")
    ] = None


class CameraPatchOsdSettings(ApiModel):
    """On Screen Display settings."""

    is_date_enabled: Annotated[
        bool | None, Field(alias="isDateEnabled", description="Whether to show the date in the OSD.")
    ] = None
    is_debug_enabled: Annotated[
        bool | None, Field(alias="isDebugEnabled", description="Whether debug info is enabled.")
    ] = None
    is_logo_enabled: Annotated[
        bool | None, Field(alias="isLogoEnabled", description="Whether to show the logo in the bottom right corner.")
    ] = None
    is_name_enabled: Annotated[
        bool | None, Field(alias="isNameEnabled", description="Whether to show the name in the OSD.")
    ] = None
    overlay_location: Annotated[
        Literal["topLeft", "topMiddle", "topRight", "bottomLeft", "bottomMiddle", "bottomRight"] | str | None,
        Field(alias="overlayLocation", description="The location of the overlay on the screen."),
    ] = None


class CameraPatchSmartDetectSettings(ApiModel):
    """Smart detection settings for the camera."""

    audio_types: Annotated[
        list[
            Literal[
                "alrmSmoke",
                "alrmCmonx",
                "alrmSiren",
                "alrmBabyCry",
                "alrmSpeak",
                "alrmBark",
                "alrmBurglar",
                "alrmCarHorn",
                "alrmGlassBreak",
            ]
            | str
        ]
        | None,
        Field(alias="audioTypes"),
    ] = None
    object_types: Annotated[
        list[Literal["person", "vehicle", "package", "licensePlate", "face", "animal"] | str] | None,
        Field(alias="objectTypes"),
    ] = None


class CreatedRtspsStreams(ApiModel):
    """The RTSPS stream URLs for the camera"""

    high: Redacted[str] | None = None
    low: Redacted[str] | None = None
    medium: Redacted[str] | None = None
    package: Redacted[str] | None = None


class ExistingRtspsStreams(ApiModel):
    """The RTSPS stream URLs for the camera. All qualities (high, medium, low) are available for all cameras. The package quality is only available for cameras with hasPackageCamera: true."""

    high: Redacted[str] | None = None
    low: Redacted[str] | None = None
    medium: Redacted[str] | None = None
    package: Redacted[str] | None = None


type LcdMessage = Annotated[
    Annotated[LcdMessageDoNotDisturb, Tag("LcdMessageDoNotDisturb")]
    | Annotated[LcdMessageLeavePackageAtDoor, Tag("LcdMessageLeavePackageAtDoor")]
    | Annotated[LcdMessageCustomMessage, Tag("LcdMessageCustomMessage")]
    | Annotated[LcdMessageImage, Tag("LcdMessageImage")]
    | Annotated[OtherLcdMessage, Tag("OtherLcdMessage")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "DO_NOT_DISTURB": "LcdMessageDoNotDisturb",
                "LEAVE_PACKAGE_AT_DOOR": "LcdMessageLeavePackageAtDoor",
                "CUSTOM_MESSAGE": "LcdMessageCustomMessage",
                "IMAGE": "LcdMessageImage",
            },
            "OtherLcdMessage",
        )
    ),
]
"""LCD message: one of its variants, by `type`; `OtherLcdMessage` for one siteline doesn't know."""


class LcdMessageCustomMessage(ApiModel):
    """Show a custom text message on the doorbell"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["CUSTOM_MESSAGE"] = "CUSTOM_MESSAGE"
    reset_at: Annotated[
        float | None,
        Field(
            alias="resetAt",
            description='UNIX timestamp when doorbell message should be removed (if not set then `nvr.doorbellSettings.defaultMessageResetTimeoutMs` is used, if set to `null` then interpreted as "forever")',
        ),
    ] = None
    text: Annotated[str, Field(description="The custom text message to show on the doorbell")]


class LcdMessageDoNotDisturb(ApiModel):
    """Show a pre-defined "do not disturb" message on the doorbell"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["DO_NOT_DISTURB"] = "DO_NOT_DISTURB"
    reset_at: Annotated[
        float | None,
        Field(
            alias="resetAt",
            description='UNIX timestamp when doorbell message should be removed (if not set then `nvr.doorbellSettings.defaultMessageResetTimeoutMs` is used, if set to `null` then interpreted as "forever")',
        ),
    ] = None


class LcdMessageImage(ApiModel):
    """Show a custom image on the doorbell"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["IMAGE"] = "IMAGE"
    reset_at: Annotated[
        float | None,
        Field(
            alias="resetAt",
            description='UNIX timestamp when doorbell message should be removed (if not set then `nvr.doorbellSettings.defaultMessageResetTimeoutMs` is used, if set to `null` then interpreted as "forever")',
        ),
    ] = None
    text: Annotated[str, Field(description="The ID of the custom image to show on the doorbell")]


class LcdMessageLeavePackageAtDoor(ApiModel):
    """Show a pre-defined "leave package at door" message on the doorbell"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["LEAVE_PACKAGE_AT_DOOR"] = "LEAVE_PACKAGE_AT_DOOR"
    reset_at: Annotated[
        float | None,
        Field(
            alias="resetAt",
            description='UNIX timestamp when doorbell message should be removed (if not set then `nvr.doorbellSettings.defaultMessageResetTimeoutMs` is used, if set to `null` then interpreted as "forever")',
        ),
    ] = None


class LcdMessageUnion(ApiModel):
    """LCD message union"""

    reset_at: Annotated[
        float | None,
        Field(
            alias="resetAt",
            description='UNIX timestamp when doorbell message should be removed (if not set then `nvr.doorbellSettings.defaultMessageResetTimeoutMs` is used, if set to `null` then interpreted as "forever")',
        ),
    ] = None
    text: str | None = None
    type: Literal["LEAVE_PACKAGE_AT_DOOR", "DO_NOT_DISTURB", "CUSTOM_MESSAGE", "IMAGE"] | str | None = None


class LedSettings(ApiModel):
    """LED settings."""

    flood_led: Annotated[bool, Field(alias="floodLed", description="Indicates whether the flood LED is enabled.")]
    is_enabled: Annotated[bool, Field(alias="isEnabled", description="Indicates whether the status LED is enabled.")]
    welcome_led: Annotated[bool, Field(alias="welcomeLed", description="Indicates whether the welcome LED is enabled.")]


class OsdSettings(ApiModel):
    """On Screen Display settings."""

    is_date_enabled: Annotated[bool, Field(alias="isDateEnabled", description="Whether to show the date in the OSD.")]
    is_debug_enabled: Annotated[bool, Field(alias="isDebugEnabled", description="Whether debug info is enabled.")]
    is_logo_enabled: Annotated[
        bool, Field(alias="isLogoEnabled", description="Whether to show the logo in the bottom right corner.")
    ]
    is_name_enabled: Annotated[bool, Field(alias="isNameEnabled", description="Whether to show the name in the OSD.")]
    overlay_location: Annotated[
        Literal["topLeft", "topMiddle", "topRight", "bottomLeft", "bottomMiddle", "bottomRight"] | str,
        Field(alias="overlayLocation", description="The location of the overlay on the screen."),
    ]


class OtherLcdMessage(ApiModel):
    """A variant of `LcdMessage` siteline doesn't know yet: its common fields."""

    reset_at: Annotated[
        float | None,
        Field(
            alias="resetAt",
            description='UNIX timestamp when doorbell message should be removed (if not set then `nvr.doorbellSettings.defaultMessageResetTimeoutMs` is used, if set to `null` then interpreted as "forever")',
        ),
    ] = None
    type: Annotated[
        str,
        Field(
            json_schema_extra={"not": {"enum": ["CUSTOM_MESSAGE", "DO_NOT_DISTURB", "IMAGE", "LEAVE_PACKAGE_AT_DOOR"]}}
        ),
    ]


class RtspsStreamsCreate(ApiModel):
    """RTSPS streams create"""

    qualities: Annotated[
        list[Literal["high", "medium", "low", "package"] | str],
        Field(
            description="Array of quality levels of RTSPS streams. All qualities (high, medium, low) are available for all cameras. The package quality is only available for cameras with hasPackageCamera: true."
        ),
    ]


class SmartDetectSettings(ApiModel):
    """Smart detection settings for the camera."""

    audio_types: Annotated[
        list[
            Literal[
                "alrmSmoke",
                "alrmCmonx",
                "alrmSiren",
                "alrmBabyCry",
                "alrmSpeak",
                "alrmBark",
                "alrmBurglar",
                "alrmCarHorn",
                "alrmGlassBreak",
            ]
            | str
        ],
        Field(alias="audioTypes"),
    ]
    object_types: Annotated[
        list[Literal["person", "vehicle", "package", "licensePlate", "face", "animal"] | str],
        Field(alias="objectTypes"),
    ]


class TalkbackSession(ApiModel):
    """Talkback session information"""

    bits_per_sample: Annotated[int, Field(alias="bitsPerSample", description="Bits per sample.")]
    codec: Annotated[str, Field(description="Audio format to use.")]
    sampling_rate: Annotated[int, Field(alias="samplingRate", description="Sampling Rate.")]
    url: Annotated[Redacted[str], Field(description="Talkback stream URL")]

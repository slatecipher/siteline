# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `speakers` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "Speaker",
    "SpeakerFeatureFlags",
    "SpeakerPatch",
    "SpeakerSoundTest",
    "SpeakerState",
]


class Speaker(ApiModel):
    """Speaker"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["speaker"], Field(alias="modelKey", description="The model key of the speaker")] = (
        "speaker"
    )
    feature_flags: Annotated[SpeakerFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of speaker")]
    is_mic_enabled: Annotated[
        bool, Field(alias="isMicEnabled", description="Whether or not the microphone on the speaker is enabled.")
    ]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    mic_volume: Annotated[int, Field(alias="micVolume", description="Mic volume: a number from 0-100.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    speaker_state: Annotated[SpeakerState, Field(alias="speakerState")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    volume: Annotated[int, Field(description="Speaker volume: a number from 0-100.")]


class SpeakerFeatureFlags(ApiModel):
    """Feature flags of the speaker"""

    has_mic: Annotated[bool, Field(alias="hasMic", description="Whether the device has a microphone.")]


class SpeakerPatch(ApiModel):
    """Speaker patch"""

    is_mic_enabled: Annotated[
        bool | None, Field(alias="isMicEnabled", description="Whether or not the microphone on the speaker is enabled.")
    ] = None
    mic_volume: Annotated[int | None, Field(alias="micVolume", description="Mic volume: a number from 0-100.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    volume: Annotated[int | None, Field(description="Speaker volume: a number from 0-100.")] = None


class SpeakerSoundTest(ApiModel):
    """Speaker sound test"""

    volume: Annotated[
        int | None,
        Field(description="The volume for testing the speaker sound. Defaults to the configured device volume."),
    ] = None


class SpeakerState(ApiModel):
    """Real-time state of Speaker"""

    mode: Annotated[Literal["listen", "talk"] | str, Field(description="Current mode of the speaker")]
    status: Annotated[
        Literal["idle", "streaming", "playing", "tts_playing", "uploading"] | str,
        Field(description="Current status of the speaker"),
    ]

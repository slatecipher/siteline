# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `chimes` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "Chime",
    "ChimePatch",
    "RingSettings",
]


class Chime(ApiModel):
    """Chime"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["chime"], Field(alias="modelKey", description="The model key of the chime")] = "chime"
    camera_ids: Annotated[
        list[str],
        Field(alias="cameraIds", description="The list of (doorbell-only) cameras which this chime is paired to."),
    ]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of chime")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    ring_settings: Annotated[
        list[RingSettings],
        Field(
            alias="ringSettings",
            description="List of custom ringtone settings for (doorbell-only) cameras paired to this chime.",
        ),
    ]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class ChimePatch(ApiModel):
    """Chime patch"""

    camera_ids: Annotated[
        list[str] | None,
        Field(alias="cameraIds", description="The list of (doorbell-only) cameras which this chime is paired to."),
    ] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    ring_settings: Annotated[
        list[RingSettings] | None,
        Field(
            alias="ringSettings",
            description="List of custom ringtone settings for (doorbell-only) cameras paired to this chime.",
        ),
    ] = None


class RingSettings(ApiModel):
    """Ring settings"""

    camera_id: Annotated[
        str, Field(alias="cameraId", description="Which paired (doorbell-only) camera do these settings refer to.")
    ]
    repeat_times: Annotated[
        float, Field(alias="repeatTimes", description="How many times should the ringtone be repeated")
    ]
    ringtone_id: Annotated[
        str,
        Field(
            alias="ringtoneId",
            description="The ID of the ringtone that should be played when the (doorbell-only) camera is rung.",
        ),
    ]
    volume: Annotated[
        float, Field(description="How loud should the ringtone be played. 0 being silent and 100 the loudest.")
    ]

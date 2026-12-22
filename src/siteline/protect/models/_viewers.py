# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `viewers` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "Viewer",
    "ViewerPatch",
]


class Viewer(ApiModel):
    """Viewer"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["viewer"], Field(alias="modelKey", description="The model key of the viewer")] = (
        "viewer"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of viewer")]
    liveview: Annotated[str | None, Field(description="The primary key of liveview")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    stream_limit: Annotated[
        float, Field(alias="streamLimit", description="Count of maximum supported parallel live streams.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class ViewerPatch(ApiModel):
    """Viewer patch"""

    liveview: Annotated[str | None, Field(description="The primary key of liveview")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None

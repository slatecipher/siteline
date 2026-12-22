# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `live_views` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "LiveViewCreate",
    "LiveViewPatch",
    "Liveview",
    "LiveviewSlots",
]


class LiveViewCreate(ApiModel):
    """Live view create"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["liveview"], Field(alias="modelKey", description="The model key of the liveview")] = (
        "liveview"
    )
    id: Annotated[str, Field(description="The primary key of liveview")]
    is_default: Annotated[
        bool, Field(alias="isDefault", description="Whether this live view is the default one for all viewers.")
    ]
    is_global: Annotated[
        bool,
        Field(alias="isGlobal", description="Whether this live view is global and available system-wide to all users"),
    ]
    layout: Annotated[
        float,
        Field(
            description="The number of slots this live view contains. Which as a consequence also affects the layout of the live view."
        ),
    ]
    name: Annotated[str, Field(description="The name of this live view.")]
    owner: Annotated[str, Field(description="The primary key of user")]
    slots: Annotated[
        list[LiveviewSlots],
        Field(
            description="List of cameras visible in each given slot. And cycling settings for each slot if it has multiple cameras listed."
        ),
    ]


class LiveViewPatch(ApiModel):
    """Live view patch"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["liveview"], Field(alias="modelKey", description="The model key of the liveview")] = (
        "liveview"
    )
    id: Annotated[str, Field(description="The primary key of liveview")]
    is_default: Annotated[
        bool, Field(alias="isDefault", description="Whether this live view is the default one for all viewers.")
    ]
    is_global: Annotated[
        bool,
        Field(alias="isGlobal", description="Whether this live view is global and available system-wide to all users"),
    ]
    layout: Annotated[
        float,
        Field(
            description="The number of slots this live view contains. Which as a consequence also affects the layout of the live view."
        ),
    ]
    name: Annotated[str, Field(description="The name of this live view.")]
    owner: Annotated[str, Field(description="The primary key of user")]
    slots: Annotated[
        list[LiveviewSlots],
        Field(
            description="List of cameras visible in each given slot. And cycling settings for each slot if it has multiple cameras listed."
        ),
    ]


class Liveview(ApiModel):
    """Liveview"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["liveview"], Field(alias="modelKey", description="The model key of the liveview")] = (
        "liveview"
    )
    id: Annotated[str, Field(description="The primary key of liveview")]
    is_default: Annotated[
        bool, Field(alias="isDefault", description="Whether this live view is the default one for all viewers.")
    ]
    is_global: Annotated[
        bool,
        Field(alias="isGlobal", description="Whether this live view is global and available system-wide to all users"),
    ]
    layout: Annotated[
        float,
        Field(
            description="The number of slots this live view contains. Which as a consequence also affects the layout of the live view."
        ),
    ]
    name: Annotated[str, Field(description="The name of this live view.")]
    owner: Annotated[str, Field(description="The primary key of user")]
    slots: Annotated[
        list[LiveviewSlots],
        Field(
            description="List of cameras visible in each given slot. And cycling settings for each slot if it has multiple cameras listed."
        ),
    ]


class LiveviewSlots(ApiModel):
    """Which cameras will be visible in a given slot and how will they be cycled through"""

    cameras: list[str]
    cycle_interval: Annotated[
        float,
        Field(
            alias="cycleInterval",
            description="How long should each camera stream be shown for in seconds until we cycle to the next camera",
        ),
    ]
    cycle_mode: Annotated[
        Literal["motion", "time"] | str,
        Field(
            alias="cycleMode",
            description="Whether to switch to next camera in slot based on motion events or a strict time interval",
        ),
    ]

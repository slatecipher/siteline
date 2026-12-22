# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `alarm_hubs` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "AlarmHubOutputTrigger",
    "AlarmHubPatch",
]


class AlarmHubOutputTrigger(ApiModel):
    """Trigger output request body"""

    delay: Annotated[int | None, Field(description="Delay in milliseconds before the output activates")] = None
    duration: Annotated[
        int | None,
        Field(
            description="Duration in milliseconds to keep the output active. 0 means indefinite until manually turned off."
        ),
    ] = None
    enable: Annotated[
        bool | None,
        Field(description="Set to true to turn on, false to turn off. If omitted, toggles the current state."),
    ] = None


class AlarmHubPatch(ApiModel):
    """Alarm hub patch"""

    name: Annotated[str | None, Field(description="The name of the device.")] = None

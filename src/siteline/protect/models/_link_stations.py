# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `link_stations` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "LinkStationPatch",
]


class LinkStationPatch(ApiModel):
    """Link station patch"""

    name: Annotated[str | None, Field(description="The name of the device.")] = None

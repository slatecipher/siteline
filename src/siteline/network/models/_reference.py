# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `reference` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.network.models._common import UserOrOrchestratedEntityMetadata, UserOrSystemDefinedOrDerivedEntityMetadata

__all__ = [
    "Country",
    "DeviceTag",
    "DpiApplication",
    "DpiCategory",
    "RadiusProfileOverview",
    "WanOverview",
]


class Country(ApiModel):
    """Country"""

    code: Annotated[str, Field(description="The country code in ISO 3166-1 alpha-2 format.")]
    name: Annotated[str, Field(description="The country name.")]


class DeviceTag(ApiModel):
    """Device tag"""

    device_ids: Annotated[list[UUID], Field(alias="deviceIds")]
    id: UUID
    metadata: UserOrOrchestratedEntityMetadata
    name: str


class DpiApplication(ApiModel):
    """DPI application"""

    id: int
    name: str


class DpiCategory(ApiModel):
    """DPI category"""

    id: int
    name: str


class RadiusProfileOverview(ApiModel):
    """RADIUS profile overview"""

    id: UUID
    metadata: UserOrSystemDefinedOrDerivedEntityMetadata
    name: str


class WanOverview(ApiModel):
    """WAN overview"""

    id: UUID
    name: str

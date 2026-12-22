# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `sites` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "SiteOverview",
]


class SiteOverview(ApiModel):
    """Site overview"""

    id: UUID
    internal_reference: Annotated[
        str, Field(alias="internalReference", description="Internal unique name of the site used in older APIs")
    ]
    name: str

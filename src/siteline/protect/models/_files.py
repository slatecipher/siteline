# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `files` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "FileSchema",
]


class FileSchema(ApiModel):
    """File schema"""

    name: Annotated[str, Field(description="Unique ID for the asset file")]
    original_name: Annotated[
        str | None, Field(alias="originalName", description="Original filename of the uploaded file")
    ] = None
    path: Annotated[str, Field(description="Path to the file on the filesystem")]
    type: Annotated[Literal["animations"] | str, Field(description="Device asset file type")]

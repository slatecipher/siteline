"""A page of a list, as every UniFi list endpoint answers."""

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel


class Page[T](ApiModel):
    """One page of a list, and where it sits in the whole.

    `data` holds the items; `total_count` counts every item that matches, on
    every page, so `list(..., limit=0).total_count` counts them in one
    request.
    """

    offset: int = Field(description="How many items come before this page.")
    limit: int = Field(description="The most items a page holds; the console caps it at 200 (1000 for vouchers).")
    count: int = Field(description="How many items this page holds.")
    total_count: Annotated[int, Field(alias="totalCount", description="How many items match, on every page.")]
    data: list[T] = Field(description="The items.")

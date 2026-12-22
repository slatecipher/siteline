"""A page of a list, as every Site Manager list endpoint answers."""

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.site_manager.models._common import Text


class TokenPage[T](ApiModel):
    """A page of a list, and the token for the next one."""

    data: list[T]
    next_token: Annotated[
        Text, Field(alias="nextToken", description="Pass it as `next_token` for the next page; none on the last.")
    ] = None

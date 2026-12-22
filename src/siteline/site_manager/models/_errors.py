"""The body of Site Manager's error answers."""

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.site_manager.models._common import Text


class SiteManagerError(ApiModel):
    """The body of a failed Site Manager request."""

    code: Annotated[str | None, Field(description="Such as `DATA_NOT_FOUND`; none for some errors, such as a 400.")] = (
        None
    )
    http_status_code: Annotated[int, Field(alias="httpStatusCode")]
    message: str = ""
    trace_id: Annotated[Text, Field(alias="traceId", description="Quote it to Ubiquiti's support.")] = None

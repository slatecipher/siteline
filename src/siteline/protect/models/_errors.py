"""The bodies of Protect's error answers, and those every console app shares."""

from typing import Annotated, Any

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.network.models._errors import ConnectorError, ConsoleError, ConsoleErrorDetail

__all__ = ["ConnectorError", "ConsoleError", "ConsoleErrorDetail", "ErrorBody", "ProtectError"]


class ProtectError(ApiModel):
    """The UniFi Protect application's answer to a request it refuses or fails.

    A `clientx.StatusError` holds it in `body`. Some answers have no body,
    such as a 409 for a talkback session already open, or a 503 for a
    snapshot of a camera that's offline.
    """

    error: str = Field(description="What went wrong, for a person, such as `'id' is required`.")
    name: str = Field(description="The error's name, such as `BAD_REQUEST` or `API_ERROR`.")
    cause: Annotated[
        dict[str, Any] | None, Field(description="What caused it, with its own `error` and `name`, if Protect says.")
    ] = None


type ErrorBody = ProtectError | ConnectorError | ConsoleError
"""Any of the error bodies a request can get, local or through the cloud."""

# Repeated for the error model's own use, which needs a value at runtime.
ERROR_MODEL = ProtectError | ConnectorError | ConsoleError

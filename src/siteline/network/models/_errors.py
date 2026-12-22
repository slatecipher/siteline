"""The bodies of the console's error answers."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import Field

from siteline._model_base import ApiModel

type ApiErrorCode = (
    Literal[
        "api.resource-not-found",
        "api.request.invalid-filter",
        "api.request.argument-type-mismatch",
        "api.request.error",
        "api.unexpected-error",
        "api.authentication.missing-credentials",
    ]
    | str
)


class ApiError(ApiModel):
    """The UniFi Network application's answer to a request it refuses or fails.

    It answers every error this way, 400, 404 and 500 alike, and a
    `clientx.StatusError` holds it in `body`.
    """

    status_code: Annotated[int, Field(alias="statusCode", description="The HTTP status, such as `404`.")]
    status_name: Annotated[str, Field(alias="statusName", description="The status's name, such as `NOT_FOUND`.")]
    code: ApiErrorCode = Field(description="What went wrong, such as `api.resource-not-found`.")
    message: str = Field(description="What went wrong, for a person, such as `Requested resource does not exist`.")
    timestamp: datetime = Field(description="When the console answered.")
    request_path: Annotated[str, Field(alias="requestPath", description="The path the console received.")]
    request_id: Annotated[
        str, Field(alias="requestId", description="The request's ID in the console's log, to report a 500.")
    ]


class ConnectorError(ApiModel):
    """The cloud connector's answer when it can't reach or use the console.

    Such as a 401 for a wrong Site Manager key, a 403 for a console the key's
    owner doesn't own, a 408 when the console didn't answer within 25
    seconds, or a 429 when the console's 100 requests a minute are used up.
    """

    code: str = Field(description="What went wrong, such as `rate_limit` or `DeviceTimeout`.")
    http_status_code: Annotated[int, Field(alias="httpStatusCode", description="The HTTP status, such as `429`.")]
    message: str = Field(description="What went wrong, for a person.")
    trace_id: Annotated[str, Field(alias="traceId", description="The request's ID, to report it to Ubiquiti.")]


class ConsoleErrorDetail(ApiModel):
    """What UniFi OS says went wrong."""

    code: int = Field(description="The HTTP status, such as `401`.")
    message: str = Field(description="What went wrong, such as `Unauthorized`.")


class ConsoleError(ApiModel):
    """UniFi OS's own answer, before the request reaches UniFi Network.

    A missing or wrong API key gets it, with status 401: a key from the
    console's Network application (Integrations) is needed for a local
    console, a Site Manager key for the cloud connector.
    """

    error: ConsoleErrorDetail


type ErrorBody = ApiError | ConnectorError | ConsoleError
"""Any of the error bodies a request can get, local or through the cloud."""

# Repeated for the error model's own use, which needs a value at runtime.
ERROR_MODEL = ApiError | ConnectorError | ConsoleError

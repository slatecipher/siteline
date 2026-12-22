"""`api_error`, which reads an error's body."""

from clientx import StatusError

from siteline.network.models._errors import ApiError, ConnectorError, ConsoleError


def api_error(error: StatusError) -> ApiError | ConnectorError | ConsoleError | None:
    """Return the console's or connector's explanation of a failed request.

    A 4xx or 5xx response raises `clientx.StatusError`, whose `body` ClientX
    types as `Any`: this gives it its type. It's an `ApiError` from UniFi
    Network (most errors, with a `code` such as `api.resource-not-found`), a
    `ConsoleError` from UniFi OS (a missing or wrong API key, 401), a
    `ConnectorError` from the cloud connector, or `None` for a body that's
    none of them, such as a proxy's HTML page.

    Example:
        try:
            api.devices.get(site_id, device_id)
        except StatusError as error:
            match api_error(error):
                case ApiError(code="api.resource-not-found"):
                    ...
    """
    body: object = error.body
    return body if isinstance(body, ApiError | ConnectorError | ConsoleError) else None

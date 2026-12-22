"""`protect_error`, which reads an error's body."""

from clientx import StatusError

from siteline.protect.models._errors import ConnectorError, ConsoleError, ProtectError


def protect_error(error: StatusError) -> ProtectError | ConnectorError | ConsoleError | None:
    """Return the console's or connector's explanation of a failed request.

    A 4xx or 5xx response raises `clientx.StatusError`, whose `body` ClientX
    types as `Any`: this gives it its type. It's a `ProtectError` from UniFi
    Protect, a `ConsoleError` from UniFi OS (a missing or wrong API key,
    401), a `ConnectorError` from the cloud connector, or `None` for an
    answer with no body, such as Protect's 409 for a talkback session
    already open, or its 503 for a device that's offline.

    Example:
        try:
            api.cameras.start_talkback(camera_id)
        except StatusError as error:
            if error.status_code == 409:
                ...  # another session is open
            elif explanation := protect_error(error):
                print(explanation.error)
    """
    body: object = error.body
    return body if isinstance(body, ProtectError | ConnectorError | ConsoleError) else None

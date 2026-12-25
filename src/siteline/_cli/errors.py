"""Turn request errors into messages a person at the command line can act on."""

import ssl
from typing import Any

import click
from httpx2 import HTTPStatusError, RequestError
from pydantic import ValidationError


class ConsoleGroup(click.Group):
    """A group whose subcommands' connection errors become `ClickException`s."""

    def invoke(self, ctx: click.Context) -> Any:
        try:
            return super().invoke(ctx)
        except ssl.SSLCertVerificationError as error:
            raise click.ClickException(f"The console's certificate isn't trusted: {error}") from error
        except (RequestError, OSError) as error:
            why = str(error) or type(error).__name__
            raise click.ClickException(f"Couldn't reach the console: {why}") from error


def request_problem(error: Exception, server: str, app: str) -> str:
    """Say what went wrong with a request to `server`, which runs `app`."""
    name = server[0].upper() + server[1:]
    match error:
        case HTTPStatusError() if error.response.status_code == 401:
            return f"{name} refused the API key."
        case HTTPStatusError():
            return f"{name} answered {error.response.status_code}."
        case ssl.SSLCertVerificationError():
            return f"{name}'s certificate isn't trusted: {error}."
        case RequestError():
            # Some errors, such as timeouts, have no message.
            return f"Couldn't reach {server}: {str(error) or type(error).__name__}."
        case ValidationError():
            return f"It doesn't answer as {app} does."
        case _:  # Such as a console ID `cloud()` refuses.
            return str(error)

"""Turn request errors into messages a person at the command line can act on."""

import ssl
from typing import Any

import click
from httpx2 import RequestError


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

"""The `siteline` command, and `python -m siteline`.

The root command decides where the consoles come from, once, for every
subcommand: the saved files, in the folder `--config` names or the default
one, or with `--env` or `--env-file`, the one console the environment names.
`siteline setup` saves a console, `siteline trust HOST` prints a console's
key pin, and `siteline mcp` serves the AI tools.

`import siteline` never imports this package, so the library doesn't load
click.
"""

from pathlib import Path
from typing import Any

import click

from siteline._cli.consoles import Consoles, Source
from siteline._cli.errors import ConsoleGroup
from siteline._cli.mcp import mcp_command
from siteline._cli.setup import setup_command
from siteline._cli.trust import trust_command

CONTEXT: dict[str, Any] = {"help_option_names": ["-h", "--help"], "max_content_width": 100}


@click.group(cls=ConsoleGroup, context_settings=CONTEXT)
@click.version_option(package_name="siteline")
@click.option(
    "--config",
    type=click.Path(file_okay=False, path_type=Path),
    metavar="DIR",
    help="The folder that holds the saved consoles' config.toml and credentials.toml, rather than ~/.config/siteline.",
)
@click.option(
    "--env",
    is_flag=True,
    help="Use the console UNIFI_HOST or UNIFI_CLOUD_ID names, with UNIFI_API_KEY, and UNIFI_PORT and "
    "UNIFI_KEY_PIN on your network, rather than the saved ones.",
)
@click.option(
    "--env-file",
    type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help="Like --env, but read the variables from a .env file. Variables already set win.",
)
@click.pass_context
def cli(ctx: click.Context, config: Path | None, env: bool, env_file: Path | None) -> None:
    """siteline, a third-party client for the UniFi Network API."""
    ctx.obj = Consoles(Source(config, env, env_file))


cli.add_command(setup_command)
cli.add_command(trust_command)
cli.add_command(mcp_command)

"""Where the `siteline` subcommands get their consoles: `Consoles`.

The root command puts a `Consoles` on click's context, from its options, and a
subcommand takes it with `@pass_consoles`:

    @click.command()
    @pass_consoles
    def mcp_command(consoles: Consoles) -> None:
        config = consoles.config(None)
        ...

It reads nothing until a subcommand asks, so `setup`, `trust` and `--help`
work with nothing saved, and it says what's wrong, as a click error, for every
subcommand alike.
"""

import os
from dataclasses import dataclass
from functools import cached_property
from pathlib import Path

import click

from siteline._auth import ApiKey
from siteline._cli.cloud import find_console_id
from siteline._config import (
    API_KEY_VARIABLE,
    CLOUD_VARIABLE,
    CONFIG_FILE,
    ENV_NAME,
    HOST_VARIABLE,
    SITE_MANAGER_KEY_VARIABLE,
    CloudConsole,
    ConsoleConfig,
    ConsoleConfigs,
    default_dir,
    env_variables,
    is_console_id,
    load_config,
    load_env,
)


@dataclass(frozen=True)
class Source:
    """Where the root command's options say the consoles come from.

    Attributes:
        config: The folder of the saved files, or `None` for the default one.
        env: Whether to use the console the environment names instead.
        env_file: A `.env` file to read the environment's variables from.
    """

    config: Path | None
    env: bool
    env_file: Path | None

    def __post_init__(self) -> None:
        """Raise `UsageError` if --env or --env-file comes with --config."""
        if self.from_env and self.config is not None:
            raise click.UsageError(f"{self.env_option} names a console of its own: leave out --config.")

    @property
    def from_env(self) -> bool:
        """Whether the console comes from the environment, not saved files."""
        return self.env or self.env_file is not None

    @property
    def env_option(self) -> str:
        """The option that chose the environment, for messages."""
        return "--env-file" if self.env_file is not None else "--env"


class Consoles:
    """The consoles the root command's options choose, as ready clients."""

    def __init__(self, source: Source) -> None:
        self._source = source

    @property
    def directory(self) -> Path:
        """The folder of the saved files, which `setup` writes.

        Raises:
            click.UsageError: With --env or --env-file, which name no folder.
        """
        if self._source.from_env:
            raise click.UsageError(
                f"{_command()} saves consoles: leave out {self._source.env_option}, or use --config."
            )
        return default_dir() if self._source.config is None else self._source.config

    def config(self, name: str | None) -> ConsoleConfig:
        """Return the console named `name`, or the default one.

        Raises:
            click.UsageError: For a name with --env or --env-file, a name
                that isn't saved, or a wrong variable.
        """
        if self._source.from_env:
            self._refuse_name(name)
            return self._env_console
        configs = self._configs
        if name is None:
            return configs.default
        if name not in configs:
            raise click.UsageError(f"No console named {name} is saved. The saved ones are {', '.join(configs)}.")
        return configs[name]

    def site_manager_key(self, name: str | None) -> ApiKey:
        """Return the Site Manager key of a console's account.

        It's the key saved with the console, or a cloud console's own, or
        else `UNIFI_SITE_MANAGER_KEY`. With --env, the variable comes first,
        and no console need be named.

        Raises:
            click.UsageError: If there's none, or it can't be a key.
        """
        if self._source.from_env:
            self._refuse_name(name)
            variable = env_variables(self._source.env_file)
            key = variable(SITE_MANAGER_KEY_VARIABLE)
            if not key and variable(CLOUD_VARIABLE):
                key = variable(API_KEY_VARIABLE)
            fix = f"set {SITE_MANAGER_KEY_VARIABLE}"
        else:
            config = self.config(name)
            key = config.api_key if isinstance(config, CloudConsole) else config.site_manager_key
            key = key or os.environ.get(SITE_MANAGER_KEY_VARIABLE)
            fix = f"save one with `siteline setup {config.name}`, or set {SITE_MANAGER_KEY_VARIABLE}"
        if not key or not key.strip():
            raise click.UsageError(f"Site Manager needs a key from unifi.ui.com, Settings, API Keys: {fix}.")
        try:
            return ApiKey(key.strip())
        except ValueError as error:
            raise click.UsageError(f"The Site Manager key: {error}") from error

    def _refuse_name(self, name: str | None) -> None:
        if name is not None:
            raise click.UsageError(f"--console chooses a saved console: leave out {self._source.env_option}.")

    @cached_property
    def _env_console(self) -> ConsoleConfig:
        """The environment's console, looked up once if it's by name.

        A Site Manager key of its own looks it up, when there's one.
        """
        env_file = self._source.env_file
        variable = env_variables(env_file)
        wanted, api_key = variable(CLOUD_VARIABLE), variable(API_KEY_VARIABLE)
        try:
            if wanted and api_key and not variable(HOST_VARIABLE) and not is_console_id(wanted):
                console_id = find_console_id(wanted, variable(SITE_MANAGER_KEY_VARIABLE) or api_key)
                return CloudConsole(name=ENV_NAME, console_id=console_id, api_key=api_key)
            return load_env(env_file=env_file)
        except (LookupError, ValueError) as error:
            raise click.UsageError(str(error)) from error

    @cached_property
    def _configs(self) -> ConsoleConfigs:
        """The saved consoles, read once."""
        return _load_saved(self.directory)


pass_consoles = click.make_pass_decorator(Consoles)


def _command() -> str:
    """Return the running command's name, such as `siteline setup`."""
    return click.get_current_context().command_path


def _load_saved(directory: Path) -> ConsoleConfigs:
    """Load the saved consoles, with errors a person can fix.

    With nothing saved, it says how to save a console, rather than which file
    is missing. Otherwise, a missing file or a wrong value names the file.
    """
    if not (directory / CONFIG_FILE).exists():
        raise click.UsageError(
            f"No console is saved in {directory}: save one with `siteline setup`, or use the one {HOST_VARIABLE} "
            f"or {CLOUD_VARIABLE} names with `siteline --env`."
        )
    try:
        return load_config(directory=directory)
    except OSError as error:
        raise click.ClickException(f"Can't read {error.filename}: {error.strerror}.") from error
    except ValueError as error:
        raise click.ClickException(str(error)) from error

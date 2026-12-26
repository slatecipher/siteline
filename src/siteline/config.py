"""Load the consoles saved on this computer, or the environment's.

`siteline setup` saves consoles by name in `$SITELINE_CONFIG_DIR`, else
`$XDG_CONFIG_HOME/siteline`, else `~/.config/siteline`, unless a call names
its own `directory=`:

    config.toml        each console's address and certificate check
    credentials.toml   each console's API key, in a section of the same name

`config.toml` has a section per console, and `default` names the one to use
when none is named. A console on your network has a `host`, a `port` if it
isn't 443, and a `key_pin` or a `certificate` file, relative to the folder.
One through the cloud connector has a `console_id`:

    default = "home"

    [home]
    host = "192.168.1.1"
    key_pin = "F8JxcvZj+wRNxMOLik1rylrmELnrr7dOu68PFy7o5as="

    [office]
    console_id = "942A6FF6...:1234567890"

`credentials.toml` holds the API keys, readable only by you:

    [home]
    api_key = "..."

    [office]
    api_key = "..."

To connect to one, `UniFiNetwork.from_config()` does it all: it loads the
default console, or the one named, and builds the client.

Example:
    from siteline import ApiKey, UniFiNetwork
    from siteline.config import CloudConsole, LocalConsole, load_config

    config = load_config().default
    auth = ApiKey(config.api_key)
    match config:
        case LocalConsole():
            api = UniFiNetwork.local(
                config.host, port=config.port, auth=auth, verify=config.verify
            )
        case CloudConsole():
            api = UniFiNetwork.cloud(config.console_id, auth=auth)

`load_config()` returns a `ConsoleConfigs`, a mapping of the consoles by
name, whose `default` is the default one. `load_env()` returns the one the
`UNIFI_*` variables name instead, as `siteline --env` uses:

    api = UniFiNetwork.from_config(load_env())
"""

from siteline._config import CloudConsole, ConsoleConfig, ConsoleConfigs, LocalConsole, load_config, load_env

__all__ = ["CloudConsole", "ConsoleConfig", "ConsoleConfigs", "LocalConsole", "load_config", "load_env"]

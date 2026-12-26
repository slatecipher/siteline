# Connecting to a console

siteline reaches a console's UniFi Network application on your network, or through Ubiquiti's cloud connector. Either way, it needs an API key.

## Creating an API key

To connect on your network, create a key in the console's UniFi Network application, under **Settings › Control Plane › Integrations**. To connect through the cloud, create a Site Manager key at unifi.ui.com, under **Settings › API Keys**.

Pass the key as `auth=ApiKey(key)`. It goes in the `X-API-KEY` header, and never shows in a `repr`.

> [!WARNING]
> A key acts with its creator's rights, usually an admin's. It can read WiFi passphrases, open the firewall and remove devices. Read it from the environment or a secrets store, never from your code.

## Pinning the console's key

To connect on your network, pin the console's public key, since its certificate is self-signed. `siteline trust` prints the pin:

```bash
$ siteline trust 192.168.1.1
Console:      192.168.1.1:443
Subject:      CN=unifi.local
Expires:      2026-12-26
Fingerprint:  SHA256 3A:1F:...
Key pin:      F8JxcvZj+wRNxMOLik1rylrmELnrr7dOu68PFy7o5as=
```

It sends nothing but the handshake. Check the fingerprint against the certificate in UniFi OS's settings, or run it on a network you trust. Then pass the pin to `console_key()`:

<!-- docs_src/connecting/key_pin.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork, console_key

# The pin `siteline trust 192.168.1.1` printed: the SHA-256 of the console's public key.
pin = os.environ["UNIFI_KEY_PIN"]

with UniFiNetwork.local(
    "192.168.1.1", auth=ApiKey(os.environ["UNIFI_API_KEY"]), verify=console_key(pin)
) as api:
    print(api.info.get().application_version)
```

Each connection checks the key before the request, so the API key never reaches another server. Any other key fails with `httpx2.ConnectError`. [`console_key`](reference.md#trusting-a-console) in the reference has the details.

> [!NOTE]
> **When the certificate is renewed:** whether UniFi OS keeps the key when it renews its certificate is unconfirmed: if `console_key` starts refusing the console after a renewal, check the new certificate and run `siteline trust` again, or `siteline setup` for a saved console.

## Trusting a certificate instead

To trust a certificate from a certificate authority, such as your own, leave `verify=True` or pass the authority's file. Nothing needs redoing when the certificate is renewed.

To trust the console's own certificate file, pass it to `console_certificate()`:

<!-- docs_src/connecting/certificate.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork, console_certificate

# The console's own certificate, saved as PEM. Trusted until it's replaced.
verify = console_certificate("unifi-console.pem")

with UniFiNetwork.local(
    "192.168.1.1", auth=ApiKey(os.environ["UNIFI_API_KEY"]), verify=verify
) as api:
    print(api.info.get().application_version)
```

It trusts that exact certificate, so a renewal breaks it, even with the same key. The key pin survives one that keeps the key, so it's the better choice.

> [!WARNING]
> `verify=False` turns the check off, and siteline warns when you use it. Anyone on the network path could then read the API key and reconfigure the network.

## Connecting through the cloud

To reach a console from anywhere, connect through Ubiquiti's cloud connector with `UniFiNetwork.cloud()`. It takes the console's ID from [Site Manager](site-manager.md#reading-an-account), and a Site Manager key:

<!-- docs_src/connecting/cloud.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork

# A Site Manager API key, and the console's ID from Site Manager's hosts.
with UniFiNetwork.cloud(
    "942A6FF6E8A10000000000000000000000000000000000000000:1234567890",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
) as api:
    for site in api.sites.iter():
        print(site.name)
```

`api.ui.com` has a public certificate, so there's no pin to check. The console needs UniFi OS 5.0.3 or later.

> [!NOTE]
> The connector allows 100 requests a minute for each console, and answers 429 past that. `cloud()` waits as the connector asks, then retries, up to three times.

## Saving a console

To use a console without its key in the environment, save it once with `siteline setup`:

```bash
siteline setup home
```

It asks whether the console is on your network or reached through the cloud:

- **On your network,** it shows the certificate to check, then saves the key pin. Then it asks for the API key.
- **Through the cloud,** it asks for the Site Manager key, then lists your account's consoles to choose from.

It checks the key by reading UniFi Network's version, or UniFi Protect's on a console that runs only that, such as a UNVR. Then it saves the console.

For a console on your network, it offers to save a [Site Manager key](site-manager.md#creating-a-site-manager-key) too. `siteline mcp` uses it to [serve Site Manager](mcp.md#serving-site-manager-too).

The first console saved is the default. To add another, run it with a new name, such as `siteline setup office`. A saved name replaces that console.

## Connecting to a saved console

To connect to a saved console, use `from_config()`, with its name, or none for the default:

<!-- docs_src/connecting/saved.py -->
```python
from siteline import UniFiNetwork

with UniFiNetwork.from_config() as api:  # the default console, or from_config("office")
    print(api.info.get().application_version)
```

It builds the client as `local()` or `cloud()` would, with the saved key pin. `AsyncUniFiNetwork` has it too.

## Reading the saved settings

To read the saved consoles yourself, use `load_config()`, from `siteline.config`:

<!-- docs_src/connecting/load_config.py -->
```python
from siteline import ApiKey, UniFiNetwork
from siteline.config import LocalConsole, load_config

configs = load_config()  # the consoles `siteline setup` saved, by name
for name, console in configs.items():
    where = console.host if isinstance(console, LocalConsole) else console.console_id
    print(f"{name}: {where}")

console = configs.default
if isinstance(console, LocalConsole):
    auth = ApiKey(console.api_key)
    with UniFiNetwork.local(
        console.host, auth=auth, port=console.port, verify=console.verify
    ) as api:
        print(api.info.get().application_version)
```

It returns the consoles by name:

- **A `LocalConsole`** is on your network. Its `verify` is ready for a client's `verify=`.
- **A `CloudConsole`** is reached through the cloud, by its `console_id`.

It reads only the saved files, never the environment. A console with a wrong value raises `ValueError`, naming the file to fix.

## Choosing where they're saved

siteline saves the consoles in `~/.config/siteline` by default. It uses the first of these that's set, for every command and for `load_config()`:

1. `--config DIR`, before the subcommand, as in `siteline --config DIR setup`, or `load_config(directory=...)`.
2. `SITELINE_CONFIG_DIR`.
3. `$XDG_CONFIG_HOME/siteline`, when `XDG_CONFIG_HOME` is an absolute path.
4. `~/.config/siteline`.

## Writing the files by hand

To save a console without `siteline setup`, write the two files yourself:

- **`config.toml`** names the default console, and each console's address and key pin, or its ID through the cloud.
- **`credentials.toml`** holds each console's API key, in a section of the same name. Only you can read it.

```toml
# config.toml
default = "home"

[home]
host = "192.168.1.1"
key_pin = "F8JxcvZj+wRNxMOLik1rylrmELnrr7dOu68PFy7o5as="

[office]
console_id = "942A6FF6...:1234567890"
```

```toml
# credentials.toml
[home]
api_key = "..."

[office]
api_key = "..."
```

A console can also give `port`, if it isn't 443, or `certificate`, the path of its certificate file, relative to the folder. In `credentials.toml`, a console on your network can also give `site_manager_key`.

> [!WARNING]
> Make the files, and their folder, readable only by you. `credentials.toml` holds the API keys.

## Using the environment

To use one console without saving a file, such as in a container, put `--env` before the subcommand. It reads these variables, and `--env-file FILE` reads them from a `.env` file:

| Variable | What it holds |
|---|---|
| `UNIFI_HOST` | The address of a console on your network. |
| `UNIFI_PORT` | Its HTTPS port, if it isn't 443. |
| `UNIFI_KEY_PIN` | Its key pin, which `siteline trust HOST` prints. Required with `UNIFI_HOST`. |
| `UNIFI_CLOUD_ID` | Or a console reached through the cloud: [its ID, its name or `auto`](#naming-a-cloud-console). |
| `UNIFI_API_KEY` | The API key. Required. |
| `UNIFI_SITE_MANAGER_KEY` | A Site Manager key, for `siteline mcp --apps site_manager`. |

Variables already set win over the file's, and an empty one counts as not set.

In your own code, `load_env()` reads the same variables:

<!-- docs_src/connecting/environment.py -->
```python
from siteline import UniFiNetwork
from siteline.config import load_env

# The console UNIFI_HOST or UNIFI_CLOUD_ID names, or load_env(env_file=".env").
with UniFiNetwork.from_config(load_env()) as api:
    print(api.info.get().application_version)
```

It returns the console, for `from_config()`. A missing or wrong variable raises `ValueError`, naming it.

## Naming a cloud console

To use a cloud console without finding its ID, set `UNIFI_CLOUD_ID` to its name in Site Manager, or to `auto`:

```bash
export UNIFI_CLOUD_ID=auto
siteline --env mcp
```

- **A name,** such as `Home`, finds the console with that name, in any case.
- **`auto`** uses your account's only console. With several, the command stops and lists each one's name and ID.
- **An ID** needs no lookup, so it still works after the console is renamed.

The command looks a name up in Site Manager each time it starts. The key needs to read Site Manager for that, as well as UniFi Applications.

> [!NOTE]
> `load_env()` sends no request, so it takes only an ID.

## Connecting to another URL

To reach the API at a URL `local()` doesn't build, pass it to `UniFiNetwork(base_url, auth=...)`, up to `/v1`.

> [!NOTE]
> The self-hosted UniFi Network application, not on a console, is thought to serve the API at `https://HOST:8443/proxy/network/integration/v1`. siteline hasn't been tried against one.

## Setting timeouts and retries

To wait longer, or retry failed requests, pass `timeout=` in seconds and `retry=` a `clientx.Retry`:

<!-- docs_src/connecting/retry.py -->
```python
import os

from clientx import Retry
from siteline import ApiKey, UniFiNetwork, console_key

with UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
    timeout=20.0,  # seconds, for each try
    retry=Retry(status_forcelist={502, 503, 504}),  # up to 3 retries of these answers
) as api:
    print(api.info.get().application_version)
```

The timeout is 10 seconds by default, and 30 through the cloud. A local client doesn't retry by default, since a console answers quickly or not at all. ClientX's [Retries](https://github.com/slatecipher/ClientX/blob/mainline/docs/configuration.md#retries) explains every option.

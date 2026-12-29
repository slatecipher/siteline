# API reference

Every public name in siteline, and each method on a client: what it does, and how its AI tool is marked. Each method's docstring has the details, such as its arguments, limits and errors.

| Name | What it is |
|---|---|
| [`UniFiNetwork`, `AsyncUniFiNetwork`](#network-clients) | The sync and async clients for UniFi Network's Integration API. |
| [`UniFiProtect`, `AsyncUniFiProtect`](#protect-clients) | The sync and async clients for UniFi Protect's Integration API. |
| [`UniFiSiteManager`, `AsyncUniFiSiteManager`](#site-manager-clients) | The sync and async clients for UniFi Site Manager. |
| [`ApiKey`](#api-keys) | The credentials, for a client's `auth=`. |
| [`console_key`, `console_certificate`, `key_pin`](#trusting-a-console) | Trusting a console's self-signed certificate. |
| [`NETWORK_VERSIONS`, `__version__`](#versions) | The UniFi Network and Protect releases siteline was modeled on, and siteline's own version. |
| [`siteline.config`](#saved-consoles) | `load_config()` and the saved consoles, and `load_env()`. |
| [`siteline.network.filters`](#filters) | Building filters in UniFi's syntax. |
| [`siteline.network.api_error`, `siteline.protect.protect_error`](#errors) | The console's or connector's reason for an error. |
| [`siteline.network.webhooks`](#webhooks) | Verifying and parsing the Hotspot's webhooks. |
| [`siteline.network.models`, `siteline.protect.models`, `siteline.site_manager.models`](#models) | The models of request and response bodies. |
| [`siteline.protect.subscriptions`](#protect-subscriptions) | Protect's subscriptions, with the `ws` extra. |
| [`siteline.mcp`](#mcp-server) | The MCP server, with the `mcp` extra. |
| [`siteline`](#command-line) | The command line. |

## Network clients

```py
UniFiNetwork.local(host, *, auth, port=None, verify=True, timeout=10.0, retry=None, transport=None)
UniFiNetwork.cloud(console_id, *, auth, timeout=30.0, retry=..., transport=None)
UniFiNetwork.from_config(console=None, *, directory=None, transport=None)
UniFiNetwork(base_url, *, auth, verify=True, timeout=10.0, retry=None, transport=None)
```

`local()` connects to a console on your network, `cloud()` through Ubiquiti's cloud connector, and `from_config()` to a saved console. The constructor takes any URL, up to `/v1`. `AsyncUniFiNetwork` has the same constructors, and its methods are coroutines. See [Connecting to a console](connecting.md) and [Async clients](async.md).

| Argument | What it is |
|---|---|
| `auth` | An `ApiKey`, or any `httpx2.Auth`. |
| `verify` | `True`, a certificate authority's file, or an `ssl.SSLContext`, such as from `console_key()`. |
| `timeout` | Seconds to wait for each try. |
| `retry` | A `clientx.Retry`. `cloud()` retries the connector's 429s by default. |
| `transport` | An `httpx2` transport in place of the network, for tests. |

Close a client when you're done: leave its `with` block, or call `close()`, or `await aclose()`.

## Protect clients

```py
UniFiProtect.local(host, *, auth, port=None, verify=True, timeout=10.0, retry=None, transport=None)
UniFiProtect.cloud(console_id, *, auth, timeout=30.0, retry=..., transport=None)
UniFiProtect.from_config(console=None, *, directory=None, transport=None)
```

The same constructors and arguments as the [Network clients](#network-clients), and the same API key. `AsyncUniFiProtect` has them too, and its methods are coroutines. See [UniFi Protect](protect.md).

## Site Manager clients

```py
UniFiSiteManager(*, auth, base_url="https://api.ui.com/v1", timeout=30.0, retry=..., transport=None)
```

`AsyncUniFiSiteManager` takes the same arguments, and its methods are coroutines. It retries a 429 or a 502 by default. See [Site Manager](site-manager.md).

## API keys

<!-- api: siteline.ApiKey -->

```py
ApiKey(key: str)
```

Send a UniFi API key in the `X-API-KEY` header of every request.

A local console takes a key from its UniFi Network application
(Integrations, then Create API Key); the cloud connector takes a Site
Manager key (unifi.ui.com, Settings, API Keys). The key acts with its
creator's rights, so keep it out of code: read it from the environment or
a secrets store. Its `repr` never shows it.

| Error | Raised |
|---|---|
| `ValueError` | If `key` is empty or only whitespace, or has any other character than visible ASCII, such as a space, tab, line break or letter outside ASCII. |

<!-- /api -->

## Trusting a console

See [Pinning the console's key](connecting.md#pinning-the-consoles-key).

<!-- api: siteline.console_key -->

```py
console_key(pin: str) -> ssl.SSLContext
```

Trust the console whose certificate has this public key, and no other.

The pin is the SHA-256 of the certificate's public key, in base64, as
`siteline trust HOST` prints it (`sha256/` before it, and hex, work too).
A renewed certificate for the same key keeps working; a new key fails
with `ssl.SSLCertVerificationError`, before the request, and so the API
key, is sent.

The certificate's chain, name and dates aren't checked: the key is. The
console is usually reached by an address its certificate doesn't name.

| Error | Raised |
|---|---|
| `ValueError` | If `pin` isn't a SHA-256 digest. |

<!-- /api -->

<!-- api: siteline.console_certificate -->

```py
console_certificate(certificate: str | bytes | PathLike[str]) -> ssl.SSLContext
```

Trust this one certificate, the console's own, until it's replaced.

`certificate` is the PEM text, or a path to a PEM file. The name isn't
checked, as the console is usually reached by an address its certificate
doesn't name, and Python 3.13's strict checks are relaxed, as a UniFi
console's certificate lacks the extensions they require. A renewed
certificate isn't trusted, even for the same key: prefer `console_key`.

<!-- /api -->

<!-- api: siteline.key_pin -->

```py
key_pin(der: bytes) -> str
```

Return the pin of a DER certificate's public key: its SHA-256, in base64.

That's the SubjectPublicKeyInfo's digest, as `curl --pinnedpubkey` and
`openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`
compute it.

| Error | Raised |
|---|---|
| `ValueError` | If `der` isn't a certificate, or its key is of a kind `cryptography` can't read. |

<!-- /api -->

## Versions

- **`NETWORK_VERSIONS`** maps `network` and `protect` to the UniFi Network and UniFi Protect releases siteline was modeled on, which [Compatibility](compatibility.md) names.
- **`__version__`** is siteline's own version, from its installed metadata.

## Saved consoles

See [Saving a console](connecting.md#saving-a-console).

<!-- api: siteline.config.load_config -->

```py
load_config(*, directory: Path | None = None) -> ConsoleConfigs
```

Load the saved consoles, by name, and which one is the default.

It reads each console's address and certificate check from `config.toml`,
and its API key from the section of the same name in `credentials.toml`,
in `directory`, or else in `$SITELINE_CONFIG_DIR`,
`$XDG_CONFIG_HOME/siteline` or `~/.config/siteline`, the first set. It
reads only those files: `UNIFI_API_KEY` and the other variables in the
environment don't count. Every console is checked: one with a wrong value
raises, rather than being skipped.

| Argument | Description |
|---|---|
| `directory` | The folder of the saved files, in place of the default. |

| Error | Raised |
|---|---|
| `FileNotFoundError` | If `config.toml`, `credentials.toml` or a certificate file is missing. |
| `ValueError` | If a file isn't valid TOML, `config.toml` has no console, a wrong value or a `default` that names no console, or a console has no API key. |

<!-- /api -->

<!-- api: siteline.config.load_env -->

```py
load_env(*, env_file: Path | str | None = None) -> LocalConsole | CloudConsole
```

Load the console the environment names, as `siteline --env` does.

`UNIFI_HOST` names a console on your network, with `UNIFI_KEY_PIN`, and
`UNIFI_PORT` if it isn't 443. `UNIFI_CLOUD_ID` names one reached through
the cloud, by its ID, not its name: only the `siteline` command looks a
name up. Either needs `UNIFI_API_KEY`. A console on your
network takes `UNIFI_SITE_MANAGER_KEY` too, as its `site_manager_key`.
An empty variable counts as not set. It never reads the saved files, and
sends nothing.

| Argument | Description |
|---|---|
| `env_file` | A `.env` file to read the variables from too. Those already set win over the file's, whose values are read as written, without `${...}` expansion. The environment stays as it was. |

| Error | Raised |
|---|---|
| `FileNotFoundError` | If `env_file` is missing. |
| `ValueError` | If a variable is missing or wrong, naming it. |

<!-- /api -->

<!-- api: siteline.config.LocalConsole -->

```py
LocalConsole(
    *,
    name: str,
    host: str,
    port: int,
    api_key: str,
    verify: ssl.SSLContext,
    site_manager_key: str | None = None,
)
```

A saved console on your network, ready to connect to.

| Attribute | Description |
|---|---|
| `name` | Its name in the saved files, such as `home`. |
| `host` | Its address or name, such as `192.168.1.1`. |
| `port` | Its HTTPS port, usually 443. |
| `api_key` | Its API key, left out of the `repr`. |
| `verify` | An `ssl.SSLContext` that trusts its certificate, by the key pin or the certificate file saved for it, for a client's `verify=`. |
| `site_manager_key` | A Site Manager API key saved with it, for its account, or `None`. Left out of the `repr`. |

<!-- /api -->

<!-- api: siteline.config.CloudConsole -->

```py
CloudConsole(*, name: str, console_id: str, api_key: str)
```

A saved console reached through Ubiquiti's cloud connector.

| Attribute | Description |
|---|---|
| `name` | Its name in the saved files, such as `office`. |
| `console_id` | Its ID in Site Manager, such as `942A6FF6...:1234567890`. |
| `api_key` | The Site Manager API key, left out of the `repr`. |

<!-- /api -->

<!-- api: siteline.config.ConsoleConfigs -->

```py
ConsoleConfigs(consoles: Mapping[str, LocalConsole | CloudConsole], default: str)
```

The saved consoles, by name, and which one is the default.

It's a mapping, so `configs["office"]` is the console named `office`,
and iterating over it yields the names.

<!-- /api -->

## Filters

See [Building a filter](lists.md#building-a-filter).

<!-- api: siteline.network.filters.field -->

```py
field(name: str) -> Property
```

Return a property to filter on, by its API name, such as `macAddress`.

<!-- /api -->

<!-- api: siteline.network.filters.all_of siteline.network.filters.any_of siteline.network.filters.literal siteline.network.filters.like_escape -->

| Name | Description |
|---|---|
| `all_of` | Match items that match every filter: `and(...)`. |
| `any_of` | Match items that match any of the filters: `or(...)`. |
| `literal` | Write one value as UniFi's filter syntax does. Raises: ValueError: For a `datetime` without a timezone, whose moment is unknown. |
| `like_escape` | Escape `.`, `*` and `\` so `like` matches them as they are. |

<!-- /api -->

## Errors

See [Errors](errors.md).

<!-- api: siteline.network.api_error -->

```py
api_error(error: StatusError) -> ApiError | ConnectorError | ConsoleError | None
```

Return the console's or connector's explanation of a failed request.

A 4xx or 5xx response raises `clientx.StatusError`, whose `body` ClientX
types as `Any`: this gives it its type. It's an `ApiError` from UniFi
Network (most errors, with a `code` such as `api.resource-not-found`), a
`ConsoleError` from UniFi OS (a missing or wrong API key, 401), a
`ConnectorError` from the cloud connector, or `None` for a body that's
none of them, such as a proxy's HTML page.

<!-- /api -->

<!-- api: siteline.protect.protect_error -->

```py
protect_error(error: StatusError) -> ProtectError | ConnectorError | ConsoleError | None
```

Return the console's or connector's explanation of a failed request.

A 4xx or 5xx response raises `clientx.StatusError`, whose `body` ClientX
types as `Any`: this gives it its type. It's a `ProtectError` from UniFi
Protect, a `ConsoleError` from UniFi OS (a missing or wrong API key,
401), a `ConnectorError` from the cloud connector, or `None` for an
answer with no body, such as Protect's 409 for a talkback session
already open, or its 503 for a device that's offline.

<!-- /api -->

## Webhooks

See [Hotspot webhooks](webhooks.md).

<!-- api: siteline.network.webhooks.verify -->

```py
verify(
    secret: str,
    signature: str,
    body: bytes,
    *,
    tolerance: float = 300,
    now: float | None = None,
) -> None
```

Check that the console signed this request, recently.

The signature is `HMAC-SHA256(secret, "<t>.<body>")`, in hex, sent as
`X-UniFi-Signature: t=<unix seconds>,v1=<hex>`.

| Argument | Description |
|---|---|
| `secret` | The `whsec_...` secret from the Hotspot page, all of it. |
| `signature` | The `X-UniFi-Signature` header. |
| `body` | The request's body, exactly as received: before any JSON parsing, which would change it. |
| `tolerance` | How old, or how far in the future, `t` may be, in seconds. |
| `now` | The time to compare `t` with; the current time by default. |

| Error | Raised |
|---|---|
| `SignatureError` | When the header is missing parts, `t` is out of tolerance, or no `v1` matches. |

<!-- /api -->

<!-- api: siteline.network.webhooks.parse -->

```py
parse(body: bytes | str) -> Event
```

Decode a webhook's body into its event's model.

Verify the signature first: `parse` trusts the body.

| Error | Raised |
|---|---|
| `pydantic.ValidationError` | When the body isn't an event. |

<!-- /api -->

<!-- api: siteline.network.webhooks.Approval -->

The answer to a `guest.verify` request.

Every limit is optional; one left out means no limit. Values out of
range make the console treat the answer as a rejection, so siteline
refuses them here.

<!-- /api -->

## Models

`siteline.network.models` holds UniFi Network's models and `siteline.protect.models` UniFi Protect's, each generated from its spec, and `siteline.site_manager.models` Site Manager's, written by hand. See [Models](models.md).

## Protect subscriptions

<!-- api: siteline.protect.subscriptions.Subscription -->

```py
Subscription(session: WebSocketSession, adapter: TypeAdapter[T])
```

A subscription's messages, each decoded as `T` as it arrives.

Iterating ends when Protect closes the session. A message that doesn't
fit `T` raises `pydantic.ValidationError`.

| Attribute | Description |
|---|---|
| `session` | The WebSocket session, for what iterating doesn't do, such as `ping()`. |

<!-- /api -->

## MCP server

See [AI tools and the MCP server](mcp.md).

<!-- api: siteline.mcp.create_server -->

```py
create_server(
    *,
    network: AsyncUniFiNetwork | None = None,
    protect: AsyncUniFiProtect | None = None,
    site_manager: AsyncUniFiSiteManager | None = None,
    areas: Collection[str] | None = None,
    access: Access | str | Mapping[App, Access | str] = Access.READ,
) -> FastMCP
```

Build an MCP server with the AI tools of UniFi's apps.

It serves the tools of each app given a client, named with the app
first, as in `network_devices_list`. Of those, it registers the tools
of the areas named, or of every area, that `access` allows. The server
closes the clients when it stops.

| Argument | Description |
|---|---|
| `network` | The client UniFi Network's tools call the console through. |
| `protect` | The client UniFi Protect's tools call the console through. |
| `site_manager` | The client UniFi Site Manager's tools call the account through. They're all read-only, and cover every console on it. |
| `areas` | Areas, each named with its app, such as `network.devices` and `protect.cameras`. Every area of the apps served by default. |
| `access` | What the tools may do: one level for every app, or a level for each, such as `{"network": "write"}`, where an app left out is read-only. Read-only by default. Each level's value, such as `"write"`, works too. |

| Error | Raised |
|---|---|
| `ValueError` | If no client is given, an area isn't one of the apps served, or `access` names a level or an app that isn't one. |

<!-- /api -->

<!-- api: siteline.mcp.Access -->

What the tools may do, from the least allowed to the most.

Each level includes the ones before it. As a `StrEnum`, each is its
value, as `siteline mcp --access` takes it: `Access("write")` is
`Access.WRITE`.

| Attribute | Description |
|---|---|
| `READ` | The read-only tools, which change nothing. |
| `WRITE` | Also those that add something without deleting or overwriting anything, such as creating a network or vouchers. |
| `DESTRUCTIVE` | Every tool, including those that delete, replace settings, restart devices, end a guest's access or act on the world, such as sounding a siren or switching a relay. |

<!-- /api -->

## Command line

`siteline` has three subcommands. These options go before the subcommand, as in `siteline --env mcp`:

| Option | What it does |
|---|---|
| `--config DIR` | Reads and saves the consoles in `DIR`, rather than the [default folder](connecting.md#choosing-where-theyre-saved). |
| `--env` | Uses the one console the `UNIFI_*` variables name. See [Using the environment](connecting.md#using-the-environment). |
| `--env-file FILE` | Like `--env`, reading the variables from a `.env` file. Variables already set win. |

- **`siteline setup NAME`** saves a console. See [Saving a console](connecting.md#saving-a-console).
- **`siteline trust HOST`** prints a console's key pin, with `--port` if it isn't 443. See [Pinning the console's key](connecting.md#pinning-the-consoles-key).
- **`siteline mcp`** serves the AI tools. See [AI tools and the MCP server](mcp.md).

| `siteline mcp` option | What it does |
|---|---|
| `--console NAME` | Serves this saved console, rather than the default one. |
| `--apps network,protect,site_manager` | Serves these apps' tools: any of the three. `network` by default. |
| `--access read`, `write` or `destructive` | What the tools may do, for every app. `read` by default. |
| `--access protect=read` | What one app's tools may do, over the level for every app. Repeat it for each app. |
| `--areas network.devices,protect.cameras` | Serves only these areas' tools, each named with its app. |
| `--http [HOST][:PORT]` | Serves over HTTP rather than stdio, at 127.0.0.1:8000 by default, with no authentication. |

## Network methods

Each area of `UniFiNetwork`, and its methods, with how each AI tool is marked:

- **read-only** changes nothing.
- **adds** adds something, deleting or overwriting nothing. `siteline mcp --access write` serves it.
- **destructive** deletes, replaces settings, restarts something or cuts someone off. `--access destructive` serves it. **Idempotent** means calling it twice does what calling it once does.
- **not a tool** marks `iter` methods and helpers such as `sites.default()`. A model pages with the `list` tools instead. `update` isn't a tool either: a model uses `edit`, which changes only the settings it names.

Most methods take a `site_id`, a `uuid.UUID`, such as `api.sites.default().id`. Each sends one request, but these:

- **`iter`** sends one a page.
- **`edit`** fetches, then saves.
- **`sites.default()` and `sites.find()`** filter the site list.

### `api.info`

| Method | What it does | AI tool |
|---|---|---|
| `api.info.get()` | Fetch the UniFi Network application's version, such as `11.1.61`. | read-only |

### `api.sites`

| Method | What it does | AI tool |
|---|---|---|
| `api.sites.iter(filter, limit)` | Yield every site, fetching pages as needed. | not a tool |
| `api.sites.default()` | Return the console's default site, the one every console has. | not a tool |
| `api.sites.find(name)` | Return the site with this name, as the UniFi interface shows it. | not a tool |
| `api.sites.list(offset, limit, filter)` | List the console's sites, a page at a time. | read-only |

### `api.devices`

| Method | What it does | AI tool |
|---|---|---|
| `api.devices.pending.iter(filter, limit)` | Yield every device waiting for adoption, fetching pages as needed. | not a tool |
| `api.devices.pending.list(offset, limit, filter)` | List the devices waiting to be adopted, on any site of the console. | read-only |
| `api.devices.get(site_id, device_id)` | Fetch one adopted device: model, firmware, state, ports, radios. | read-only |
| `api.devices.statistics(site_id, device_id)` | Fetch a device's latest statistics: uptime, load, CPU, traffic. | read-only |
| `api.devices.adopt(site_id, mac_address, ignore_device_limit)` | Adopt a device waiting for adoption into the site. | adds |
| `api.devices.remove(site_id, device_id)` | Remove (forget) a device, resetting it if it's online. | destructive, idempotent |
| `api.devices.restart(site_id, device_id)` | Restart (reboot) a device. | destructive |
| `api.devices.power_cycle_port(site_id, device_id, port_idx)` | Cut a switch port's PoE power briefly, rebooting what it powers. | destructive |
| `api.devices.iter(site_id, filter, limit)` | Yield every adopted device of the site, fetching pages as needed. | not a tool |
| `api.devices.list(site_id, offset, limit, filter)` | List the site's adopted devices, a page at a time. | read-only |

### `api.device_tags`

| Method | What it does | AI tool |
|---|---|---|
| `api.device_tags.iter(site_id, filter, limit)` | Yield every device tag of the site, fetching pages as needed. | not a tool |
| `api.device_tags.list(site_id, offset, limit, filter)` | List the site's device tags and their devices, a page at a time. | read-only |

### `api.clients`

| Method | What it does | AI tool |
|---|---|---|
| `api.clients.get(site_id, client_id)` | Fetch one connected client: how it connects, where, and since when. | read-only |
| `api.clients.authorize_guest(site_id, client_id, time_limit_minutes, data_usage_limit_mbytes, rx_rate_limit_kbps, tx_rate_limit_kbps)` | Let a guest client onto the network, as the guest portal would. | destructive |
| `api.clients.unauthorize_guest(site_id, client_id)` | End a guest client's network access, as if its time had run out. | destructive, idempotent |
| `api.clients.iter(site_id, filter, limit)` | Yield every connected client of the site, fetching pages as needed. | not a tool |
| `api.clients.list(site_id, offset, limit, filter)` | List the clients connected to the site now, a page at a time. | read-only |

### `api.networks`

| Method | What it does | AI tool |
|---|---|---|
| `api.networks.get(site_id, network_id)` | Fetch one network's settings: VLAN, addressing, DHCP, zone. | read-only |
| `api.networks.references(site_id, network_id)` | List what uses a network, such as WiFi networks and firewall zones. | read-only |
| `api.networks.create(site_id, network)` | Create a network: a LAN or VLAN. | adds |
| `api.networks.update(site_id, network_id, network)` | Replace a network's settings with these. | not a tool: `edit` is |
| `api.networks.edit(site_id, network_id, changes)` | Change some of a network's settings, keeping the rest. | destructive, idempotent |
| `api.networks.delete(site_id, network_id, force)` | Delete a network: what's on it loses its connection. | destructive, idempotent |
| `api.networks.iter(site_id, filter, limit)` | Yield every network of the site, fetching pages as needed. | not a tool |
| `api.networks.list(site_id, offset, limit, filter)` | List the site's networks, a page at a time. | read-only |

### `api.wans`

| Method | What it does | AI tool |
|---|---|---|
| `api.wans.iter(site_id, limit)` | Yield every WAN connection of the site, fetching pages as needed. | not a tool |
| `api.wans.list(site_id, offset, limit)` | List the gateway's WAN (internet) connections, a page at a time. | read-only |

### `api.wifi`

| Method | What it does | AI tool |
|---|---|---|
| `api.wifi.get(site_id, wifi_id)` | Fetch one WiFi network's settings: security, bands, network, filters. | read-only |
| `api.wifi.create(site_id, wifi)` | Create a WiFi network (SSID) on the site's access points. | adds |
| `api.wifi.update(site_id, wifi_id, wifi)` | Replace a WiFi network's settings with these. | not a tool: `edit` is |
| `api.wifi.edit(site_id, wifi_id, changes)` | Change some of a WiFi network's settings, keeping the rest. | destructive, idempotent |
| `api.wifi.delete(site_id, wifi_id, force)` | Delete a WiFi network: its clients are disconnected. | destructive, idempotent |
| `api.wifi.iter(site_id, filter, limit)` | Yield every WiFi network of the site, fetching pages as needed. | not a tool |
| `api.wifi.list(site_id, offset, limit, filter)` | List the site's WiFi networks (SSIDs), a page at a time. | read-only |

### `api.guests`

| Method | What it does | AI tool |
|---|---|---|
| `api.guests.get(site_id, guest_id)` | Fetch one Hotspot guest: device, authorization, usage, details. | read-only |
| `api.guests.end_access(site_id, guest_id)` | End a Hotspot guest's network access now, and disconnect its device. | destructive, idempotent |
| `api.guests.end_access_matching(site_id, filter)` | End network access for every Hotspot guest that matches a filter. | destructive |
| `api.guests.issue_wifi_password(site_id, guest_id)` | Issue a guest a new personal WiFi password, replacing the old one. | destructive |
| `api.guests.revoke_wifi_password(site_id, guest_id)` | Revoke a guest's personal WiFi password: it stops working. | destructive, idempotent |
| `api.guests.iter(site_id, filter, limit)` | Yield every Hotspot guest of the site, fetching pages as needed. | not a tool |
| `api.guests.list(site_id, offset, limit, filter)` | List the site's Hotspot guests, a page at a time. | read-only |

### `api.vouchers`

| Method | What it does | AI tool |
|---|---|---|
| `api.vouchers.get(site_id, voucher_id)` | Fetch one voucher: its code, limits, and how many guests used it. | read-only |
| `api.vouchers.create(site_id, name, time_limit_minutes, count, authorized_guest_limit, data_usage_limit_mbytes, rx_rate_limit_kbps, tx_rate_limit_kbps)` | Create Hotspot vouchers, and return them with their codes. | adds |
| `api.vouchers.delete(site_id, voucher_id)` | Delete a voucher: its code no longer works on the portal. | destructive, idempotent |
| `api.vouchers.delete_matching(site_id, filter)` | Delete every voucher that matches a filter, such as the expired ones. | destructive, idempotent |
| `api.vouchers.iter(site_id, filter, limit)` | Yield every voucher of the site, fetching pages as needed. | not a tool |
| `api.vouchers.list(site_id, offset, limit, filter)` | List the site's Hotspot vouchers, a page at a time. | read-only |

### `api.firewall_zones`

| Method | What it does | AI tool |
|---|---|---|
| `api.firewall_zones.get(site_id, zone_id)` | Fetch one firewall zone: its name and networks. | read-only |
| `api.firewall_zones.create(site_id, zone)` | Create a custom firewall zone of networks. | adds |
| `api.firewall_zones.update(site_id, zone_id, zone)` | Replace a firewall zone's name and networks with these. | not a tool: `edit` is |
| `api.firewall_zones.edit(site_id, zone_id, changes)` | Change some of a firewall zone's settings, keeping the rest. | destructive, idempotent |
| `api.firewall_zones.delete(site_id, zone_id)` | Delete a custom firewall zone, and its policies. | destructive, idempotent |
| `api.firewall_zones.iter(site_id, filter, limit)` | Yield every firewall zone of the site, fetching pages as needed. | not a tool |
| `api.firewall_zones.list(site_id, offset, limit, filter)` | List the site's firewall zones, a page at a time. | read-only |

### `api.firewall_policies`

| Method | What it does | AI tool |
|---|---|---|
| `api.firewall_policies.get_order(site_id, source_zone_id, destination_zone_id)` | Fetch the order of the user-defined policies between two zones. | read-only |
| `api.firewall_policies.set_order(site_id, source_zone_id, destination_zone_id, order)` | Reorder the user-defined policies from one zone to another. | destructive, idempotent |
| `api.firewall_policies.get(site_id, policy_id)` | Fetch one firewall policy: its zones, action, matching and schedule. | read-only |
| `api.firewall_policies.create(site_id, policy)` | Create a firewall policy between two zones. | adds |
| `api.firewall_policies.update(site_id, policy_id, policy)` | Replace a firewall policy's settings with these. | not a tool: `edit` is |
| `api.firewall_policies.edit(site_id, policy_id, changes)` | Change some of a firewall policy's settings, keeping the rest. | destructive, idempotent |
| `api.firewall_policies.set_logging(site_id, policy_id, logging_enabled, report_flow_enabled)` | Turn a firewall policy's logging on or off, even a predefined one's. | destructive, idempotent |
| `api.firewall_policies.delete(site_id, policy_id)` | Delete a user-defined firewall policy; it stops applying right away. | destructive, idempotent |
| `api.firewall_policies.iter(site_id, filter, limit)` | Yield every firewall policy of the site, fetching pages as needed. | not a tool |
| `api.firewall_policies.list(site_id, offset, limit, filter)` | List the site's firewall policies, a page at a time. | read-only |

### `api.acl_rules`

| Method | What it does | AI tool |
|---|---|---|
| `api.acl_rules.get_order(site_id)` | Fetch the order of the user-defined ACL rules. | read-only |
| `api.acl_rules.set_order(site_id, order)` | Reorder the user-defined ACL rules; the first that matches decides. | destructive, idempotent |
| `api.acl_rules.get(site_id, rule_id)` | Fetch one ACL rule: its action, matching and enforcing switches. | read-only |
| `api.acl_rules.create(site_id, rule)` | Create an ACL rule: allow or block IPv4 or MAC traffic. | adds |
| `api.acl_rules.update(site_id, rule_id, rule)` | Replace an ACL rule's settings with these. | not a tool: `edit` is |
| `api.acl_rules.edit(site_id, rule_id, changes)` | Change some of an ACL rule's settings, keeping the rest. | destructive, idempotent |
| `api.acl_rules.delete(site_id, rule_id)` | Delete a user-defined ACL rule; the switches stop enforcing it. | destructive, idempotent |
| `api.acl_rules.iter(site_id, filter, limit)` | Yield every ACL rule of the site, fetching pages as needed. | not a tool |
| `api.acl_rules.list(site_id, offset, limit, filter)` | List the site's ACL rules, a page at a time. | read-only |

### `api.dns_policies`

| Method | What it does | AI tool |
|---|---|---|
| `api.dns_policies.get(site_id, policy_id)` | Fetch one DNS policy: a local record, or a forwarded domain. | read-only |
| `api.dns_policies.create(site_id, policy)` | Create a DNS policy: a local record, or a forwarded domain. | adds |
| `api.dns_policies.update(site_id, policy_id, policy)` | Replace a DNS policy's settings with these. | not a tool: `edit` is |
| `api.dns_policies.edit(site_id, policy_id, changes)` | Change some of a DNS policy's settings, keeping the rest. | destructive, idempotent |
| `api.dns_policies.delete(site_id, policy_id)` | Delete a DNS policy: the gateway stops applying it. | destructive, idempotent |
| `api.dns_policies.iter(site_id, filter, limit)` | Yield every DNS policy of the site, fetching pages as needed. | not a tool |
| `api.dns_policies.list(site_id, offset, limit, filter)` | List the site's DNS policies, a page at a time. | read-only |

### `api.traffic_lists`

| Method | What it does | AI tool |
|---|---|---|
| `api.traffic_lists.get(site_id, list_id)` | Fetch one traffic matching list: its ports or IP addresses. | read-only |
| `api.traffic_lists.create(site_id, traffic_list)` | Create a traffic matching list of ports, IPv4 or IPv6 addresses. | adds |
| `api.traffic_lists.update(site_id, list_id, traffic_list)` | Replace a traffic matching list's name and items with these. | not a tool: `edit` is |
| `api.traffic_lists.edit(site_id, list_id, changes)` | Change some of a traffic matching list's settings, keeping the rest. | destructive, idempotent |
| `api.traffic_lists.delete(site_id, list_id)` | Delete a traffic matching list. | destructive, idempotent |
| `api.traffic_lists.iter(site_id, filter, limit)` | Yield every traffic matching list of the site, a page at a time. | not a tool |
| `api.traffic_lists.list(site_id, offset, limit, filter)` | List the site's traffic matching lists, a page at a time. | read-only |

### `api.lags`

| Method | What it does | AI tool |
|---|---|---|
| `api.lags.get(site_id, lag_id)` | Fetch one link aggregation group: its member switches and ports. | read-only |
| `api.lags.iter(site_id, filter, limit)` | Yield every link aggregation group, fetching pages as needed. | not a tool |
| `api.lags.list(site_id, offset, limit, filter)` | List the site's link aggregation groups (LAGs), a page at a time. | read-only |

### `api.mc_lag_domains`

| Method | What it does | AI tool |
|---|---|---|
| `api.mc_lag_domains.get(site_id, domain_id)` | Fetch one MC-LAG domain: its peer switches and their LAGs. | read-only |
| `api.mc_lag_domains.iter(site_id, filter, limit)` | Yield every MC-LAG domain of the site, fetching pages as needed. | not a tool |
| `api.mc_lag_domains.list(site_id, offset, limit, filter)` | List the site's MC-LAG domains, a page at a time. | read-only |

### `api.switch_stacks`

| Method | What it does | AI tool |
|---|---|---|
| `api.switch_stacks.get(site_id, stack_id)` | Fetch one switch stack: its member switches and LAGs. | read-only |
| `api.switch_stacks.iter(site_id, filter, limit)` | Yield every switch stack of the site, fetching pages as needed. | not a tool |
| `api.switch_stacks.list(site_id, offset, limit, filter)` | List the site's switch stacks, a page at a time. | read-only |

### `api.vpn_servers`

| Method | What it does | AI tool |
|---|---|---|
| `api.vpn_servers.iter(site_id, filter, limit)` | Yield every VPN server of the site, fetching pages as needed. | not a tool |
| `api.vpn_servers.list(site_id, offset, limit, filter)` | List the gateway's VPN servers, a page at a time. | read-only |

### `api.vpn_tunnels`

| Method | What it does | AI tool |
|---|---|---|
| `api.vpn_tunnels.iter(site_id, filter, limit)` | Yield every site-to-site VPN tunnel, fetching pages as needed. | not a tool |
| `api.vpn_tunnels.list(site_id, offset, limit, filter)` | List the gateway's site-to-site VPN tunnels, a page at a time. | read-only |

### `api.radius_profiles`

| Method | What it does | AI tool |
|---|---|---|
| `api.radius_profiles.iter(site_id, filter, limit)` | Yield every RADIUS profile of the site, fetching pages as needed. | not a tool |
| `api.radius_profiles.list(site_id, offset, limit, filter)` | List the site's RADIUS profiles, a page at a time. | read-only |

### `api.countries`

| Method | What it does | AI tool |
|---|---|---|
| `api.countries.iter(filter, limit)` | Yield every country, fetching pages as needed. | not a tool |
| `api.countries.list(offset, limit, filter)` | List countries and their ISO 3166-1 codes, a page at a time. | read-only |

### `api.dpi`

| Method | What it does | AI tool |
|---|---|---|
| `api.dpi.applications.iter(filter, limit)` | Yield every DPI application, fetching pages as needed. | not a tool |
| `api.dpi.applications.list(offset, limit, filter)` | List the applications DPI recognizes, a page at a time. | read-only |
| `api.dpi.categories.iter(filter, limit)` | Yield every DPI category, fetching pages as needed. | not a tool |
| `api.dpi.categories.list(offset, limit, filter)` | List the categories of DPI applications, a page at a time. | read-only |

## Site Manager methods

Every Site Manager tool is read-only. Host IDs are strings: a hardware ID, a colon and a number.

| Method | What it does | AI tool |
|---|---|---|
| `site_manager.key_access()` | Show what the API key is, and what it can reach. | read-only |
| `site_manager.hosts.get(host_id)` | Fetch one console: its state, UniFi OS version and apps. | read-only |
| `site_manager.hosts.iter(page_size)` | Yield every console of the account, fetching pages as needed. | not a tool |
| `site_manager.hosts.list(page_size, next_token)` | List the consoles linked to the account, a page at a time. | read-only |
| `site_manager.sites.iter(page_size)` | Yield every site of the account, fetching pages as needed. | not a tool |
| `site_manager.sites.list(page_size, next_token)` | List the sites on the account's consoles, with counts and health. | read-only |
| `site_manager.devices.iter(host_ids, since, page_size)` | Yield each console's devices, fetching pages as needed. | not a tool |
| `site_manager.devices.list(host_ids, since, page_size, next_token)` | List the devices on the account's consoles, grouped by console. | read-only |
| `site_manager.isp_metrics.get(interval, duration, begin, end)` | Fetch every site's internet metrics over a time range. | read-only |
| `site_manager.isp_metrics.query(interval, query)` | Fetch the internet metrics of chosen sites, each over its own range. | read-only (a POST) |
| `site_manager.isp_metrics.summary(duration)` | Sum up how every site's internet has been: speed, latency, outages. | read-only |
| `site_manager.sd_wan.get(config_id)` | Fetch one SD-WAN configuration: its hubs, spokes and settings. | read-only |
| `site_manager.sd_wan.status(config_id)` | Fetch how an SD-WAN configuration is doing, per hub and spoke. | read-only |
| `site_manager.sd_wan.list()` | List the account's SD-WAN configurations, by name and type. | read-only |

## Protect methods

Each area of `UniFiProtect`, and its methods, with how each AI tool is marked, as for the [Network methods](#network-methods). IDs are strings, such as `66d0a3c8007ef303e4001234`. Lists return every item at once, as Protect's lists have no pages.

- **destructive** here also marks what acts on the world: sounding a siren, switching an output, setting off the alarm manager or turning a camera.
- **not a tool** marks `cameras.snapshot()`, which returns an image, `files.upload()`, which takes a file, and the subscriptions, which run until they're closed.

### `protect.info`

| Method | What it does | AI tool |
|---|---|---|
| `protect.info.get()` | Fetch the UniFi Protect application's version, such as `7.4.120`. | read-only |

### `protect.nvr`

| Method | What it does | AI tool |
|---|---|---|
| `protect.nvr.get()` | Fetch the recorder (NVR): its name, doorbell messages and arm mode. | read-only |

### `protect.cameras`

| Method | What it does | AI tool |
|---|---|---|
| `protect.cameras.ptz.start_patrol(camera_id, slot)` | Start one of a PTZ camera's patrols, moving it through its presets. | destructive |
| `protect.cameras.ptz.stop_patrol(camera_id)` | Stop a PTZ camera's patrol, leaving it where it is. | destructive, idempotent |
| `protect.cameras.ptz.go_to_preset(camera_id, slot)` | Turn a PTZ camera to one of its presets. | destructive, idempotent |
| `protect.cameras.get(camera_id)` | Fetch one camera. | read-only |
| `protect.cameras.edit(camera_id, changes)` | Change some of a camera's settings, and keep the rest. | destructive, idempotent |
| `protect.cameras.snapshot(camera_id, channel, high_quality)` | Fetch a JPEG of what a camera sees now. | not a tool |
| `protect.cameras.rtsps_streams(camera_id)` | Show which of a camera's RTSPS streams are on, by quality. | read-only |
| `protect.cameras.create_rtsps_streams(camera_id, qualities)` | Turn on a camera's RTSPS streams, for other software to record. | adds |
| `protect.cameras.remove_rtsps_streams(camera_id, qualities)` | Turn off a camera's RTSPS streams. | destructive, idempotent |
| `protect.cameras.start_talkback(camera_id)` | Open a talkback session, to speak through a camera's speaker. | adds |
| `protect.cameras.disable_mic_permanently(camera_id)` | Turn a camera's microphone off for good. | destructive, idempotent |
| `protect.cameras.list()` | List every camera, with its state, model, settings and features. | read-only |

### `protect.lights`

| Method | What it does | AI tool |
|---|---|---|
| `protect.lights.get(light_id)` | Fetch one light. | read-only |
| `protect.lights.edit(light_id, changes)` | Change some of the light's settings, and keep the rest. | destructive, idempotent |
| `protect.lights.list()` | List every light of the console's Protect. | read-only |

### `protect.sensors`

| Method | What it does | AI tool |
|---|---|---|
| `protect.sensors.get(sensor_id)` | Fetch one sensor. | read-only |
| `protect.sensors.edit(sensor_id, changes)` | Change some of the sensor's settings, and keep the rest. | destructive, idempotent |
| `protect.sensors.list()` | List every sensor of the console's Protect. | read-only |

### `protect.sirens`

| Method | What it does | AI tool |
|---|---|---|
| `protect.sirens.get(siren_id)` | Fetch one siren. | read-only |
| `protect.sirens.edit(siren_id, changes)` | Change some of the siren's settings, and keep the rest. | destructive, idempotent |
| `protect.sirens.play(siren_id, duration)` | Sound the siren, at full alarm, for a time. | destructive |
| `protect.sirens.stop(siren_id)` | Silence a siren that's sounding. | destructive, idempotent |
| `protect.sirens.test_sound(siren_id, volume)` | Play the siren's test sound, to check it works. | destructive |
| `protect.sirens.list()` | List every siren of the console's Protect. | read-only |

### `protect.speakers`

| Method | What it does | AI tool |
|---|---|---|
| `protect.speakers.get(speaker_id)` | Fetch one speaker. | read-only |
| `protect.speakers.edit(speaker_id, changes)` | Change some of the speaker's settings, and keep the rest. | destructive, idempotent |
| `protect.speakers.test_sound(speaker_id, volume)` | Play the speaker's test sound, to check it works. | destructive |
| `protect.speakers.stop_siren(speaker_id)` | Silence the siren a speaker is sounding. | destructive, idempotent |
| `protect.speakers.list()` | List every speaker of the console's Protect. | read-only |

### `protect.relays`

| Method | What it does | AI tool |
|---|---|---|
| `protect.relays.get(relay_id)` | Fetch one relay. | read-only |
| `protect.relays.edit(relay_id, changes)` | Change some of the relay's settings, and keep the rest. | destructive, idempotent |
| `protect.relays.activate_output(relay_id, output_id, state, pulse_duration)` | Switch one of a relay's outputs on or off, or toggle it. | destructive |
| `protect.relays.list()` | List every relay of the console's Protect. | read-only |

### `protect.alarm_hubs`

| Method | What it does | AI tool |
|---|---|---|
| `protect.alarm_hubs.get(alarm_hub_id)` | Fetch one alarm hub. | read-only |
| `protect.alarm_hubs.edit(alarm_hub_id, changes)` | Change some of the alarm hub's settings, and keep the rest. | destructive, idempotent |
| `protect.alarm_hubs.trigger_output(alarm_hub_id, output_id, enable, delay, duration)` | Turn one of an alarm hub's outputs on or off, or toggle it. | destructive |
| `protect.alarm_hubs.list()` | List every alarm hub of the console's Protect. | read-only |

### `protect.fobs`

| Method | What it does | AI tool |
|---|---|---|
| `protect.fobs.get(fob_id)` | Fetch one fob. | read-only |
| `protect.fobs.edit(fob_id, changes)` | Change some of the fob's settings, and keep the rest. | destructive, idempotent |
| `protect.fobs.list()` | List every fob of the console's Protect. | read-only |

### `protect.bridges`

| Method | What it does | AI tool |
|---|---|---|
| `protect.bridges.get(bridge_id)` | Fetch one bridge. | read-only |
| `protect.bridges.edit(bridge_id, changes)` | Change some of the bridge's settings, and keep the rest. | destructive, idempotent |
| `protect.bridges.list()` | List every bridge of the console's Protect. | read-only |

### `protect.link_stations`

| Method | What it does | AI tool |
|---|---|---|
| `protect.link_stations.get(link_station_id)` | Fetch one link station. | read-only |
| `protect.link_stations.edit(link_station_id, changes)` | Change some of the link station's settings, and keep the rest. | destructive, idempotent |
| `protect.link_stations.list()` | List every link station of the console's Protect. | read-only |

### `protect.chimes`

| Method | What it does | AI tool |
|---|---|---|
| `protect.chimes.get(chime_id)` | Fetch one chime. | read-only |
| `protect.chimes.edit(chime_id, changes)` | Change some of the chime's settings, and keep the rest. | destructive, idempotent |
| `protect.chimes.list()` | List every chime of the console's Protect. | read-only |

### `protect.viewers`

| Method | What it does | AI tool |
|---|---|---|
| `protect.viewers.get(viewer_id)` | Fetch one viewer. | read-only |
| `protect.viewers.edit(viewer_id, changes)` | Change some of the viewer's settings, and keep the rest. | destructive, idempotent |
| `protect.viewers.list()` | List every viewer of the console's Protect. | read-only |

### `protect.live_views`

| Method | What it does | AI tool |
|---|---|---|
| `protect.live_views.get(live_view_id)` | Fetch one live view: its name, layout and the cameras in each slot. | read-only |
| `protect.live_views.create(live_view)` | Create a live view. | adds |
| `protect.live_views.edit(live_view_id, changes)` | Change some of a live view's settings, and keep the rest. | destructive, idempotent |
| `protect.live_views.list()` | List every live view, with its layout and each slot's cameras. | read-only |

### `protect.arm_profiles`

| Method | What it does | AI tool |
|---|---|---|
| `protect.arm_profiles.external.get(profile_id)` | Fetch one external arm profile: title, schedule, whether it's armed. | read-only |
| `protect.arm_profiles.external.create(profile)` | Create an arm profile in the external alarm manager. | adds |
| `protect.arm_profiles.external.edit(profile_id, changes)` | Change some of an external arm profile's settings, and keep the rest. | destructive, idempotent |
| `protect.arm_profiles.external.delete(profile_id)` | Delete an arm profile from the external alarm manager. | destructive, idempotent |
| `protect.arm_profiles.external.arm(profile_id)` | Arm an external profile: its sensors and cameras can set off alarms. | destructive, idempotent |
| `protect.arm_profiles.external.disarm(profile_id)` | Disarm an external profile: no alarms from it until armed again. | destructive, idempotent |
| `protect.arm_profiles.external.list()` | List the external alarm manager's arm profiles. | read-only |
| `protect.arm_profiles.create(profile)` | Create an arm profile: what sets off the alarm and when. | adds |
| `protect.arm_profiles.edit(profile_id, changes)` | Change some of an arm profile's settings, and keep the rest. | destructive, idempotent |
| `protect.arm_profiles.delete(profile_id)` | Delete an arm profile. | destructive, idempotent |
| `protect.arm_profiles.select(arm_profile_id)` | Choose the arm profile that arming the alarm uses. | destructive, idempotent |
| `protect.arm_profiles.arm()` | Arm the alarm, with the arm profile chosen with `select`. | destructive, idempotent |
| `protect.arm_profiles.disarm()` | Disarm the alarm: nothing sets it off until it's armed again. | destructive, idempotent |
| `protect.arm_profiles.list()` | List the arm profiles, with their automations and schedules. | read-only |

### `protect.alarm_manager`

| Method | What it does | AI tool |
|---|---|---|
| `protect.alarm_manager.trigger(trigger_id)` | Set off the alarms configured for a webhook trigger ID. | destructive |

### `protect.files`

| Method | What it does | AI tool |
|---|---|---|
| `protect.files.upload(file_type, file)` | Upload an asset file, such as an animation for a doorbell's screen. | not a tool |
| `protect.files.list(file_type)` | List the asset files of a kind, such as a doorbell's animations. | read-only |

### `protect.users`

| Method | What it does | AI tool |
|---|---|---|
| `protect.users.get(user_id)` | Fetch one Protect user. | read-only |
| `protect.users.list()` | List Protect's users, as many as the API key may see. | read-only |

### `protect.identity_users`

| Method | What it does | AI tool |
|---|---|---|
| `protect.identity_users.get(user_id)` | Fetch one UniFi Identity user. | read-only |
| `protect.identity_users.list()` | List UniFi Identity's users with an NFC card or fingerprint enrolled. | read-only |

### `protect.pos`

| Method | What it does | AI tool |
|---|---|---|
| `protect.pos.record(camera_id, transaction)` | Record a point of sale transaction as an event of a camera. | adds |

### `protect.subscriptions`

| Method | What it does | AI tool |
|---|---|---|
| `protect.subscriptions.devices()` | Follow every device's changes: each one added, updated or removed. | not a tool |
| `protect.subscriptions.events()` | Follow Protect's events, such as motion, rings or smart detections. | not a tool |
| `protect.subscriptions.updates(*model_keys)` | Follow the changes to the kinds of model named, such as `camera`. | not a tool |

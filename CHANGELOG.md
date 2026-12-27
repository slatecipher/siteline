# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html). While the version is below 1.0, the public API may change between minor versions.

## [Unreleased]

## [0.2.2] - 2026-12-26

### Changed

- 27 AI tools have fuller descriptions, which say when to use each one, which tool to use instead, and what UniFi leaves undocumented. For example, `protect_live_views_create` explains the `id` it requires.

## [0.2.1] - 2026-12-25

### Fixed

- `siteline setup` accepts a console that runs UniFi Protect without UniFi Network, such as a UNVR. It only tried Network, so it said that the console had failed.

## [0.2.0] - 2026-12-25

### Added

- `load_env()`, in `siteline.config`, loads the console the `UNIFI_*` variables name, as `siteline --env` does, for `UniFiNetwork.from_config()`. `env_file=` reads a `.env` file.
- `siteline-mcp`, a package that runs the MCP server with `uvx siteline-mcp`. It serves the console the environment names, or else the saved one. `SITELINE_APPS` sets the apps, and `SITELINE_ACCESS` what the tools may do, for every app or each: `network=write,protect=read`.
- A one-click bundle for Claude Desktop, `siteline-mcp.mcpb`, attached to each release. It asks for an API key, and a cloud console, or an address and key pin.
- An entry in the MCP Registry, `io.github.slatecipher/siteline`, updated with each release.
- `siteline --env` finds a cloud console by its name, or the account's only one with `UNIFI_CLOUD_ID=auto`, so you needn't find its ID.

### Changed

- `siteline setup` asks for a cloud console's key first, then lists the account's consoles to choose from, rather than asking for an ID.

### Fixed

- `siteline mcp --apps protect` starts with only the `mcp` extra installed. It failed unless the `ws` extra was there too, as `uvx --from "siteline[mcp]"` leaves it out.
- `siteline --env` takes an empty variable as not set, as Docker Compose and MCP clients pass one left out. An empty `UNIFI_HOST` beside `UNIFI_CLOUD_ID` was an error.

## [0.1.0] - 2026-12-25

The first release, modeled on UniFi Network 11.1.65's Integration API, UniFi Protect 7.4.119's and Site Manager API 1.0.0.

### Added

- Support for Python 3.12 to 3.15, with inline type information (`py.typed`).
- `UniFiNetwork` and `AsyncUniFiNetwork`, with `local()` and `cloud()` constructors, covering all 79 operations of the Integration API, by area.
- `auth=` takes the credentials: `ApiKey(key)`, which sends an API key in `X-API-KEY`, or any `httpx2.Auth`.
- `console_key(pin)` and `console_certificate(pem)` to trust a console's self-signed certificate, by its public key or itself; `key_pin(der)`.
- Models generated from the spec, in `siteline.network.models`: open enums and unions, `Page[T]`, secrets as `SecretStr`, and the three error shapes, `ApiError`, `ConsoleError` and `ConnectorError`, with `api_error()`.
- `edit(site_id, id, changes)` on networks, WiFi networks, firewall zones and policies, ACL rules, DNS policies and traffic matching lists: change some settings and keep the rest, including ones siteline doesn't know. It's the AI tool for changing settings; `update` isn't a tool.
- `siteline.network.filters`, a builder for UniFi's filter syntax.
- `siteline.network.webhooks`: verify and parse the Hotspot's webhooks, and answer External Authorization.
- AI tools for every endpoint, and `siteline.mcp.create_server`.
- Saved consoles: `siteline setup NAME` checks a console's certificate and API key and saves them, its address in `config.toml` and its key in `credentials.toml`, readable only by you; `UniFiNetwork.from_config(name)` connects to one, and `siteline.config.load_config()` reads them.
- `UniFiSiteManager` and `AsyncUniFiSiteManager`, in `siteline.site_manager`, for UniFi Site Manager at `api.ui.com`: `key_access()` (what an API key reaches, and why), the account's hosts (with which apps each console runs), sites, devices, ISP metrics and SD-WAN. `isp_metrics.summary()` sums up each site's internet over the last 24 hours, or any `timedelta` up to 30 days, with only the periods that had a problem. Read-only, like the API. Models in `siteline.site_manager.models`.
- `Redacted[T]`, for personal and sensitive data siteline only reads: shown as `**********` in `repr`, logs and AI tools' results, read with `.get_secret_value()`. A Site Manager host's owner's name, email and permissions, the console's location and its serial number are `Redacted`.
- Models for UniFi Protect 7.4.119's Integration API, in `siteline.protect.models`: every camera, light, sensor, siren, relay, alarm hub and other device, arm profiles, live views, users and events, with open unions (`Device`, `Event`) and `ProtectError`. Users' names and emails, and RTSPS and talkback stream URLs, are `Redacted`.
- `UniFiProtect` and `AsyncUniFiProtect`, with `local()` and `cloud()`, covering all 83 operations of UniFi Protect 7.4.119's Integration API: cameras (with PTZ, RTSPS streams, snapshots and talkback), lights, sensors, sirens, speakers, relays, alarm hubs and other devices, live views, arm profiles, the alarm manager, asset files, users and point of sale transactions, with `protect_error()`. Only checked against the spec's own examples: siteline hasn't been run against a console with Protect devices.
- `api.subscriptions` on the Protect clients: its device, event and update subscriptions over WebSockets, each message decoded as it arrives. Needs the new `ws` extra: `pip install 'siteline[ws]'`.
- The MCP server serves a console's apps together: `siteline mcp --apps network,protect`, or `create_server(network=..., protect=...)`. Each tool's name starts with its app, as in `network_devices_list` and `protect_cameras_list`; `--areas` names each area with its app, as in `network.devices`; and `--access` takes a level for each app, such as `--access protect=read`, as well as one for every app.
- `siteline mcp --apps site_manager`, or `create_server(site_manager=...)`, serves UniFi Site Manager's 11 read-only tools for the whole Ubiquiti account. Its key is the one `siteline setup` now offers to save with a console on your network (`LocalConsole.site_manager_key`), a cloud console's own, or `UNIFI_SITE_MANAGER_KEY`.
- The `siteline` command: `siteline setup`, `siteline trust HOST` and `siteline mcp`, with `--config DIR` for the saved consoles' folder, or `--env` and `--env-file` for one console from `UNIFI_HOST` or `UNIFI_CLOUD_ID`, `UNIFI_API_KEY`, `UNIFI_PORT` and `UNIFI_KEY_PIN`.

[Unreleased]: https://github.com/slatecipher/siteline/compare/v0.2.2...HEAD
[0.2.2]: https://github.com/slatecipher/siteline/compare/v0.2.1...v0.2.2
[0.2.1]: https://github.com/slatecipher/siteline/compare/v0.2.0...v0.2.1
[0.2.0]: https://github.com/slatecipher/siteline/compare/v0.1.0...v0.2.0
[0.1.0]: https://github.com/slatecipher/siteline/releases/tag/v0.1.0

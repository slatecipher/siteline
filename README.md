<h1 align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/logo-dark.svg">
    <source media="(prefers-color-scheme: light)" srcset="docs/assets/logo-light.svg">
    <img alt="siteline" src="https://raw.githubusercontent.com/slatecipher/siteline/mainline/docs/assets/logo-light.svg" width="409">
  </picture>
</h1>

<p align="center">
  <em>A third-party, typed Python client for UniFi's APIs, Network, Protect and Site Manager, with AI tools and an MCP server.</em>
</p>

<p align="center">
  <a href="https://github.com/slatecipher/siteline/blob/mainline/pyproject.toml"><img src="https://img.shields.io/badge/python-3.12%2B-blue" alt="Python 3.12+"></a>
  <a href="https://github.com/slatecipher/siteline/actions/workflows/ci.yml"><img src="https://github.com/slatecipher/siteline/actions/workflows/ci.yml/badge.svg?branch=mainline" alt="CI"></a>
  <a href="https://github.com/slatecipher/siteline/blob/mainline/LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="License: MIT"></a>
</p>

## Overview

siteline is a typed Python client for UniFi's APIs, Network, Protect and Site Manager, sync and async:

- **Developers** get every operation of UniFi Network's and Protect's Integration APIs as typed methods that return Pydantic models, with an API key in place of an admin's password.
- **UniFi admins** reach every console on their account, on their network or through Ubiquiti's cloud, and read every site's devices and internet health from one script.
- **AI agents** get the same methods as tools, so a script and a model run the same code. `siteline mcp` serves them to Claude and other MCP clients, read-only unless you allow more.

## Install

siteline needs Python 3.12 or newer:

```bash
pip install siteline
```

For the MCP server, install the `mcp` extra:

```bash
pip install "siteline[mcp]"
```

To [follow UniFi Protect's events](https://github.com/slatecipher/siteline/blob/mainline/docs/protect.md#following-events) as they happen, over WebSockets, install the `ws` extra:

```bash
pip install "siteline[ws]"
```

Using an AI coding assistant? Point it at [llms.txt](https://github.com/slatecipher/siteline/blob/mainline/llms.txt), a short guide to siteline for models, or [llms-full.txt](https://github.com/slatecipher/siteline/blob/mainline/llms-full.txt), the whole guide in one file.

## Quickstart

First, create an API key in the console's UniFi Network application, under **Settings › Control Plane › Integrations**. Then save your console once:

```bash
siteline setup home
```

It shows the console's certificate for you to check, pins its key, then asks for the API key and checks it. Then connect in your code:

<!-- docs_src/readme/quickstart.py -->
```python
from siteline import UniFiNetwork

with UniFiNetwork.from_config() as api:  # the console `siteline setup` saved, with its key pin
    site = api.sites.default()  # GET /sites?filter=internalReference.eq('default')
    for device in api.devices.iter(site.id):  # every page of GET /sites/{id}/devices
        print(f"{device.name}: {device.model}, {device.state}")

    guests = api.clients.list(site.id, filter="access.type.eq('GUEST')", limit=0)
    print(f"{guests.total_count} guests connected")
```

To pass the address, key and pin yourself, see [Connecting to a console](https://github.com/slatecipher/siteline/blob/mainline/docs/connecting.md). For async code, use [`AsyncUniFiNetwork`](https://github.com/slatecipher/siteline/blob/mainline/docs/async.md).

## Use it from Claude

**In Claude Desktop,** download `siteline-mcp.mcpb` from the [latest release](https://github.com/slatecipher/siteline/releases/latest) and open it. It asks for an API key, and your console's address or its name in Ubiquiti's cloud.

**In Claude Code,** save your console, then add the server:

```bash
uvx siteline setup home
claude mcp add --scope user unifi -- uvx siteline-mcp@latest
```

`uvx` comes with [uv](https://docs.astral.sh/uv/getting-started/installation/), and runs siteline without installing it.

Ask "which devices are offline?" or "how many guests are connected?". The server is read-only until you allow more with `--access write` or `--access destructive`. To serve UniFi Protect and Site Manager too, add `--apps network,protect,site_manager`. [AI tools and the MCP server](https://github.com/slatecipher/siteline/blob/mainline/docs/mcp.md) covers choosing tools and serving over HTTP.

## Why siteline

siteline is built to be safe to point at a network people depend on:

- **It uses the APIs UniFi supports.** siteline calls only the Integration APIs and Site Manager, never the private API behind the web interface. A script needs no admin's password, and a change to the web interface doesn't break it.
- **It knows your console before it sends your key.** On your network, a console's certificate is self-signed, and the usual advice is to turn the check off, which hands the key to anyone on the path. siteline pins the console's key, and checks it first. Through Ubiquiti's cloud there's nothing to pin: the usual certificate check applies.
- **A change keeps what it doesn't touch.** `edit()` changes the settings you name and keeps the rest, even ones siteline doesn't know yet.
- **It's a library first.** You get typed methods for your own code, and the MCP server is built from the same ones.
- **An AI model starts with read-only access.** Through the MCP server, a model can't change anything until you allow it. You set what it may do in each app, and can limit it to the areas you name. WiFi passphrases, camera stream URLs and account owners' details are masked in what it reads.

## Features

**Connecting**

- [Saved consoles](https://github.com/slatecipher/siteline/blob/mainline/docs/connecting.md#saving-a-console): `siteline setup` checks a console's certificate and API key, then saves them.
- [A pinned key](https://github.com/slatecipher/siteline/blob/mainline/docs/connecting.md#pinning-the-consoles-key) for a console on your network, checked on every connection.
- [Ubiquiti's cloud](https://github.com/slatecipher/siteline/blob/mainline/docs/connecting.md#connecting-through-the-cloud), to reach a console from anywhere with `cloud()`.
- [Sync and async clients](https://github.com/slatecipher/siteline/blob/mainline/docs/async.md), with the same methods.

**UniFi Network**

- [All 79 operations](https://github.com/slatecipher/siteline/blob/mainline/docs/reference.md), by area, such as `api.devices`, `api.wifi` and `api.firewall_policies`.
- [Lists](https://github.com/slatecipher/siteline/blob/mainline/docs/lists.md): one page, every item, or only the count.
- [A filter builder](https://github.com/slatecipher/siteline/blob/mainline/docs/lists.md#building-a-filter) for UniFi's filters.
- [Hotspot webhooks](https://github.com/slatecipher/siteline/blob/mainline/docs/webhooks.md): verify and parse the Hotspot's calls, and answer External Authorization.

**UniFi Protect**

- [All 83 operations](https://github.com/slatecipher/siteline/blob/mainline/docs/protect.md), for cameras, lights, sensors, sirens, relays and alarms.
- [Snapshots](https://github.com/slatecipher/siteline/blob/mainline/docs/protect.md#taking-a-snapshot) from any camera.
- [Live events](https://github.com/slatecipher/siteline/blob/mainline/docs/protect.md#following-events), such as a doorbell's ring.

**Site Manager**

- [Every console, site and device](https://github.com/slatecipher/siteline/blob/mainline/docs/site-manager.md#reading-an-account) of your UniFi account.
- [Internet metrics](https://github.com/slatecipher/siteline/blob/mainline/docs/site-manager.md#reading-internet-metrics) for each site, over time.

**Models**

- [Typed models](https://github.com/slatecipher/siteline/blob/mainline/docs/models.md) for every request and answer, open to kinds a newer UniFi release adds.
- [Safe changes](https://github.com/slatecipher/siteline/blob/mainline/docs/models.md#changing-some-settings) with `edit()`.
- [Typed errors](https://github.com/slatecipher/siteline/blob/mainline/docs/errors.md), with the console's own reason.

**AI tools**

- [An MCP server](https://github.com/slatecipher/siteline/blob/mainline/docs/mcp.md) for all three APIs, with [access levels](https://github.com/slatecipher/siteline/blob/mainline/docs/mcp.md#choosing-what-a-model-may-do) and [areas](https://github.com/slatecipher/siteline/blob/mainline/docs/mcp.md#choosing-areas).
- [The same tools in your own framework](https://github.com/slatecipher/siteline/blob/mainline/docs/mcp.md#using-the-tools-in-another-framework).

## Guide

The [guide](https://github.com/slatecipher/siteline/blob/mainline/docs/README.md) has a page per task, from connecting to serving AI tools.

## Compatibility

siteline was modeled on UniFi Network 11.1.65's Integration API, UniFi Protect 7.4.119's and UniFi Site Manager 1.0.0, on Python 3.12 and newer. Protect is checked only against its spec, not a console with Protect devices. `siteline.NETWORK_VERSIONS` records the Network and Protect releases. [Compatibility](https://github.com/slatecipher/siteline/blob/mainline/docs/compatibility.md) covers newer releases, and what siteline leaves out.

## Project status

siteline is pre-1.0, so its API may change between minor versions. The [changelog](https://github.com/slatecipher/siteline/blob/mainline/CHANGELOG.md) lists each change. It's maintained in spare time. Issues and pull requests are welcome, and [CONTRIBUTING.md](https://github.com/slatecipher/siteline/blob/mainline/CONTRIBUTING.md) explains how to set up and check a change.

## Acknowledgments

siteline is built on [ClientX](https://github.com/slatecipher/ClientX), [httpx2](https://pypi.org/project/httpx2/) and [Pydantic](https://docs.pydantic.dev), and its MCP server on [FastMCP](https://gofastmcp.com).

siteline is an independent, third-party project. It's not made, endorsed or supported by Ubiquiti, and uses the names "UniFi" and "Ubiquiti" only to say what it works with. They're trademarks of Ubiquiti Inc.

## License

siteline is released under the [MIT License](https://github.com/slatecipher/siteline/blob/mainline/LICENSE).

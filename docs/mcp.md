# AI tools and the MCP server

Every endpoint method but `iter` is also an AI tool. Each has a description written for a model, and hints that say what it may change. `siteline-mcp` serves them to Claude and other MCP clients. It names each tool with its app first, such as `network_devices_list` or `protect_cameras_list`.

## Serving a console to Claude

To let Claude work with your console, save the console, then add the server to Claude Code:

```bash
uvx siteline setup home
claude mcp add --scope user unifi -- uvx siteline-mcp@latest
```

`uvx` comes with [uv](https://docs.astral.sh/uv/getting-started/installation/), and runs siteline without installing it. The server has the default [saved console](connecting.md#saving-a-console)'s UniFi Network tools, read-only. To serve another console, add `--console NAME`.

`siteline-mcp` is `siteline mcp` as a package of its own, with the same options. If you've installed siteline already, add its `mcp` extra and run `siteline mcp`:

```bash
pip install "siteline[mcp]"
```

## Adding it to Claude Desktop

To set it up in a form, download `siteline-mcp.mcpb` from the [latest release](https://github.com/slatecipher/siteline/releases/latest) and open it. Claude Desktop asks for an [API key](connecting.md#creating-an-api-key), and one of these:

- **A cloud console:** `auto` for your only one, or [its name](connecting.md#naming-a-cloud-console). It needs no terminal.
- **An address and key pin,** for a console on your network. `uvx siteline trust 192.168.1.1` prints the pin.

Its other fields choose the apps and [what a model may do](#choosing-what-a-model-may-do). To use a saved console instead, add the server to `mcpServers`, under **Settings › Developer › Edit Config**:

```json
{
  "mcpServers": {
    "unifi": {
      "command": "uvx",
      "args": ["siteline-mcp@latest"]
    }
  }
}
```

## Updating it

To update the server, restart the app or reconnect it. With `siteline-mcp@latest`, `uvx` checks PyPI for a new version each time it starts.

- **To choose when to update,** name a version, such as `siteline-mcp@0.2.0`. Without either, `uvx` keeps the version it first downloaded.
- **For Claude Desktop's bundle,** open the [latest release](https://github.com/slatecipher/siteline/releases/latest)'s `siteline-mcp.mcpb`.
- **With pip,** run `pip install --upgrade "siteline[mcp]"`.

> [!NOTE]
> With `@latest`, the server doesn't start while PyPI can't be reached, such as when your internet is down. To ask about your network then, name a version: it starts without PyPI once it's downloaded.

## Serving UniFi Protect too

To let a model see cameras, sensors and the alarm too, add `--apps network,protect`:

```bash
claude mcp add --scope user unifi -- uvx siteline-mcp@latest --apps network,protect
```

Protect takes the console's same API key, so the saved console serves both apps. To serve Protect alone, give `--apps protect`.

## Serving Site Manager too

To let a model see your whole Ubiquiti account, add `site_manager` to `--apps`. It shows every console and site, each site's internet speed and outages over time, and SD-WAN:

```bash
claude mcp add --scope user unifi -- uvx siteline-mcp@latest --apps network,site_manager
```

[Site Manager](site-manager.md) takes a key from unifi.ui.com, not the console's:

- **A console on your network** needs one of its own. `siteline setup` offers to save it, or set `UNIFI_SITE_MANAGER_KEY`.
- **A console through the cloud** has one already, so the server uses that.

> [!NOTE]
> These tools cover every console on the account, not only the one served. They're all read-only, at any `--access`.

## Serving a console from the environment

To serve a console without saving it, such as in a container, set the variables in [Using the environment](connecting.md#using-the-environment):

```bash
claude mcp add unifi --env UNIFI_HOST=192.168.1.1 --env UNIFI_KEY_PIN=... --env UNIFI_API_KEY=... \
  -- uvx siteline-mcp@latest
```

To serve one through the cloud, from anywhere, name it with `UNIFI_CLOUD_ID` in place of its address and pin. [`auto`](connecting.md#naming-a-cloud-console) is your account's only console:

```bash
claude mcp add unifi --env UNIFI_CLOUD_ID=auto --env UNIFI_API_KEY=... -- uvx siteline-mcp@latest
```

`siteline-mcp` uses the environment's console when a variable names one, and the saved one otherwise. `siteline mcp` needs `--env` before `mcp`.

`siteline-mcp` also reads two variables of its own:

| Variable | What it sets |
|---|---|
| `SITELINE_APPS` | `--apps`, such as `network,protect`. |
| `SITELINE_ACCESS` | `--access`: a level for every app, or one for each, such as `network=write,protect=read`. An `--access` argument replaces it. |

The API key is never an option, as it would show in process listings.

## Choosing what a model may do

To let a model change things, raise `--access`. Each level adds tools to the one before:

| `--access` | Tools |
|---|---|
| `read` | The default: only tools that change nothing. |
| `write` | Also tools that only add, such as creating a network, a policy or vouchers, or adopting a device. |
| `destructive` | Every tool, including those that delete, replace settings, restart devices, power-cycle ports, end a guest's access, sound a siren or switch a relay. |

The [API reference](reference.md) shows how each tool is marked:

- **UniFi Network:** 80 tools, of which 43 are read-only, 9 add and 28 are destructive.
- **UniFi Protect:** 78 tools, of which 37 are read-only, 6 add and 35 are destructive.
- **UniFi Site Manager:** 11 tools, all read-only.

> [!NOTE]
> To change settings, a model uses an `edit` tool, such as `network_networks_edit`, which keeps the settings it doesn't name. It still overwrites those it does, so it's destructive. `update` isn't a tool, since a model would build it from a `get` result, which leaves out what siteline doesn't know.

## Choosing each app's access

To give each app its own level, add `APP=LEVEL`. This lets a model change the network, but only watch Protect:

```bash
siteline mcp --apps network,protect --access write --access protect=read
```

A level alone is for every app. A level for one app wins over it, whatever their order.

> [!WARNING]
> Protect's destructive tools act on the world. A relay's output can unlock a door or open a gate, a siren sounds, and arming or disarming changes what sets off the alarm. Give Protect `destructive` only when a model should do that.

## Choosing areas

To serve only some tools, name their areas with `--areas`, each with its app, such as `--areas network.devices,network.clients`. UniFi Network's areas:

| Area | Tools |
|---|---|
| `network.acl` | `network_acl_rules_*`: switch ACL rules and their order |
| `network.clients` | `network_clients_*`: connected clients, and authorizing guests |
| `network.devices` | `network_devices_*`, `network_device_tags_list`: adopted and pending devices, statistics, adopting, restarting, power-cycling a port, removing |
| `network.dns` | `network_dns_policies_*`: local DNS records and forwarded domains |
| `network.firewall` | `network_firewall_zones_*`, `network_firewall_policies_*`: zones, policies, their order and logging |
| `network.hotspot` | `network_guests_*`, `network_vouchers_*`: Hotspot guests, personal WiFi passwords and vouchers |
| `network.info` | `network_info_get`: the application's version |
| `network.networks` | `network_networks_*`, `network_wans_list`: networks, VLANs and WANs |
| `network.reference` | `network_countries_list`, `network_dpi_applications_list`, `network_dpi_categories_list`, `network_radius_profiles_list` |
| `network.sites` | `network_sites_list` |
| `network.switching` | `network_lags_*`, `network_mc_lag_domains_*`, `network_switch_stacks_*` |
| `network.traffic_lists` | `network_traffic_lists_*`: lists of ports and addresses for firewall policies |
| `network.vpn` | `network_vpn_servers_list`, `network_vpn_tunnels_list` |
| `network.wifi` | `network_wifi_*`: WiFi networks |

UniFi Protect's:

| Area | Tools |
|---|---|
| `protect.alarm_hubs` | `protect_alarm_hubs_*`: alarm hubs, and setting off an output |
| `protect.arm_profiles` | `protect_arm_profiles_*`, `protect_alarm_manager_trigger`: arming and disarming, arm profiles, and setting off the alarm manager |
| `protect.bridges` | `protect_bridges_*` |
| `protect.cameras` | `protect_cameras_*`: cameras, their RTSPS streams, talkback and PTZ |
| `protect.chimes` | `protect_chimes_*` |
| `protect.files` | `protect_files_list`: uploaded files, such as animations |
| `protect.fobs` | `protect_fobs_*` |
| `protect.info` | `protect_info_get`: the application's version |
| `protect.lights` | `protect_lights_*` |
| `protect.link_stations` | `protect_link_stations_*` |
| `protect.live_views` | `protect_live_views_*` |
| `protect.nvrs` | `protect_nvr_get` |
| `protect.pos` | `protect_pos_record`: point-of-sale transactions on a camera's recording |
| `protect.relays` | `protect_relays_*`: relays, and switching their outputs |
| `protect.sensors` | `protect_sensors_*` |
| `protect.sirens` | `protect_sirens_*`: sirens, and sounding them |
| `protect.speakers` | `protect_speakers_*` |
| `protect.users` | `protect_users_*`, `protect_identity_users_*` |
| `protect.viewers` | `protect_viewers_*` |

UniFi Site Manager's:

| Area | Tools |
|---|---|
| `site_manager.devices` | `site_manager_devices_list`: every console's devices |
| `site_manager.hosts` | `site_manager_hosts_*`: the account's consoles, and the apps on each |
| `site_manager.isp_metrics` | `site_manager_isp_metrics_*`: internet speed, latency, packet loss and uptime |
| `site_manager.key_access` | `site_manager_key_access`: what the key can reach |
| `site_manager.sd_wan` | `site_manager_sd_wan_*`: SD-WAN configurations and their status |
| `site_manager.sites` | `site_manager_sites_list`: every console's sites, with counts and health |

## Serving it to your network

To serve the tools to every computer on your network, run siteline behind an MCP gateway. The gateway starts the server and checks each client's token, which siteline doesn't do itself. For example, [MCPHub](https://github.com/samanhappy/mcphub) takes this in its `mcp_settings.json`:

```json
{
  "mcpServers": {
    "unifi": {
      "command": "uvx",
      "args": ["siteline-mcp@latest"],
      "env": {
        "UNIFI_HOST": "192.168.1.1",
        "UNIFI_KEY_PIN": "${UNIFI_KEY_PIN}",
        "UNIFI_API_KEY": "${UNIFI_API_KEY}"
      }
    }
  }
}
```

It fills in each `${...}` from its own environment, which keeps the key out of the file.

> [!WARNING]
> Anyone with the gateway's token can use every tool it serves. Keep its authentication on, and serve only the [access](#choosing-what-a-model-may-do) you need.

## Serving over HTTP

To serve clients on other machines, add `--http`. It listens at 127.0.0.1:8000, or the host and port you give, as in `--http 127.0.0.1:9000`.

> [!WARNING]
> The HTTP server has no authentication. Keep it on loopback, or put a [gateway](#serving-it-to-your-network) or proxy that checks a token in front of it.

## Building a server in your code

To serve tools from your own program, pass a client for each app to `create_server()`, from `siteline.mcp`:

<!-- docs_src/mcp/server.py -->
```python
import os

from siteline import ApiKey, AsyncUniFiNetwork, AsyncUniFiProtect, console_key
from siteline.mcp import create_server

auth = ApiKey(os.environ["UNIFI_API_KEY"])
verify = console_key(os.environ["UNIFI_KEY_PIN"])
server = create_server(
    network=AsyncUniFiNetwork.local("192.168.1.1", auth=auth, verify=verify),
    protect=AsyncUniFiProtect.local("192.168.1.1", auth=auth, verify=verify),
    areas=["network.devices", "network.sites", "protect.cameras"],
    access={"network": "write", "protect": "read"},
)

if __name__ == "__main__":
    server.run()
```

`site_manager=` takes an `AsyncUniFiSiteManager`. `access` takes one level for every app, or a level for each. An app it leaves out is read-only. The server closes the clients when it stops.

## Using the tools in another framework

To give the tools to any agent framework, list them with ClientX's `list_tools()`. UniFi Protect's need the `ws` or `mcp` extra. Their names don't start with the app, such as `devices_list`:

<!-- docs_src/mcp/tools.py -->
```python
import os

from clientx.tools import list_tools
from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
tools = [tool for tool in list_tools(api) if tool.read_only]
for tool in tools:
    print(tool.name, tool.description.splitlines()[0])
```

A model sees only the fields siteline declares, and never the API key. Passphrases and personal WiFi passwords show as `**********`.

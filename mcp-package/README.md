# siteline-mcp

<!-- mcp-name: io.github.slatecipher/siteline -->

Ask Claude about your UniFi network: "which devices are offline?", "how has the internet been today?", "which cameras are disconnected?"

This is the MCP server of [siteline](https://github.com/slatecipher/siteline), a third-party client for UniFi's APIs. It isn't made or supported by Ubiquiti. It's read-only unless you allow more.

## Set it up

Connect in one of two ways:

- **Through Ubiquiti's cloud** is the simplest, and works from anywhere. Create a key at [unifi.ui.com](https://unifi.ui.com), under **Settings › API Keys**, that can read Site Manager and UniFi Applications.
- **On your network** sends nothing through the cloud. Create a key in the console's UniFi Network application, under **Settings › Control Plane › Integrations**. You also need the console's key pin, which `uvx siteline trust 192.168.1.1` prints.

### Claude Desktop

Download `siteline-mcp.mcpb` from the [latest release](https://github.com/slatecipher/siteline/releases/latest) and open it. Claude Desktop asks for the key, and either the cloud console or the address and key pin. For your only cloud console, enter `auto`.

### Claude Code

Install [uv](https://docs.astral.sh/uv/getting-started/installation/), then save your console and add the server:

```bash
uvx siteline setup home
claude mcp add --scope user unifi -- uvx siteline-mcp@latest
```

### Other MCP clients

Run `uvx siteline-mcp@latest`, with your console in the environment. Through the cloud:

```json
{
  "mcpServers": {
    "unifi": {
      "command": "uvx",
      "args": ["siteline-mcp@latest"],
      "env": {
        "UNIFI_CLOUD_ID": "auto",
        "UNIFI_API_KEY": "your key from unifi.ui.com"
      }
    }
  }
}
```

On your network, set `UNIFI_HOST` and `UNIFI_KEY_PIN` in place of `UNIFI_CLOUD_ID`.

This keeps the key in that file. To keep it out, run `uvx siteline setup home` and leave out `env`.

## Update it

With `siteline-mcp@latest`, restart the app: it gets the newest version each time it starts, and needs to reach PyPI to start. To choose when to update, name a version instead, such as `siteline-mcp@0.2.0`.

In Claude Desktop, open the new release's `siteline-mcp.mcpb`.

## Serve more apps

Set `SITELINE_APPS`, or add `--apps`, with any of these, separated by commas:

| App | What it covers |
|---|---|
| `network`, the default | Devices, clients, WiFi, firewall and DNS. |
| `protect` | Cameras, sensors, lights and alarms. |
| `site_manager` | Your whole account: every console, and internet speed over time. |

On your network, `site_manager` needs a key of its own from unifi.ui.com, in `UNIFI_SITE_MANAGER_KEY`.

## Allow changes

Set `SITELINE_ACCESS`, or add `--access`:

| Value | What the tools may do |
|---|---|
| `read`, the default | Change nothing. |
| `write` | Also add, such as a network or vouchers. |
| `destructive` | Everything, such as restarting devices or sounding a siren. |

To set each app's own, name it: `network=write,protect=read`.

Every option of `siteline mcp` works here too. See the [MCP server guide](https://github.com/slatecipher/siteline/blob/mainline/docs/mcp.md).

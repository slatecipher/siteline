# Security Policy

## Supported versions

siteline is pre-1.0. Security fixes go into the latest release only, so upgrade to the newest version to receive them.

## Reporting a vulnerability

**Please don't report security vulnerabilities in public issues, pull requests, or discussions.**

Report them privately through the repository's **Security** tab: **Report a vulnerability**. Describe the problem: which versions are affected, how to reproduce it, and what an attacker could do with it.

## Scope

This policy covers siteline itself: its clients, its TLS trust, its AI tools and its MCP server. Examples of what to report:

- A way for siteline to send or reveal an API key, such as to a server whose key doesn't match the pin, or in a URL, a log, an error or a tool's result.
- A way for `console_key` or `console_certificate` to trust a certificate they shouldn't.
- A way for `siteline setup` to write an API key anywhere but `credentials.toml`, or that file or its folder readable by anyone but you, or for a saved console's key to be sent to another console.
- A way for an AI model to reach a tool `siteline mcp` shouldn't serve with the options it was given, or to see a secret siteline hides.

Report vulnerabilities in UniFi itself to Ubiquiti, and those in siteline's dependencies, such as `clientx`, `httpx2`, `pydantic` or `fastmcp`, to those projects directly.

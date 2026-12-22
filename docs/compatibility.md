# Compatibility

siteline was modeled on three of UniFi's APIs:

- **UniFi Network 11.1.65**'s Integration API, version 1, checked against a console. `siteline.NETWORK_VERSIONS` records it.
- **UniFi Protect 7.4.119**'s Integration API, checked only against its spec's own examples: siteline hasn't run against a console with Protect devices. `siteline.NETWORK_VERSIONS` records it too.
- **UniFi Site Manager 1.0.0**, at `api.ui.com`, checked against an account.

Ubiquiti publishes their specs at [developer.ui.com](https://developer.ui.com). siteline runs on Python 3.12 to 3.15.

## What siteline covers

siteline covers all 79 operations of UniFi Network's Integration API, all 83 of UniFi Protect's, and every Site Manager operation but the connector's raw ones.

- Network areas: sites, devices, clients, networks, WANs, WiFi, the Hotspot, firewall zones and policies, ACL rules, DNS policies, traffic matching lists, switching, VPN, RADIUS profiles, device tags, countries, DPI.
- Protect areas: cameras, with PTZ, streams, snapshots and talkback, lights, sensors, sirens, speakers, relays, alarm hubs, fobs, bridges, link stations, chimes, viewers, live views, the recorder, arm profiles, the alarm manager, asset files, users, point of sale transactions, and subscriptions over WebSockets.
- Site Manager areas: hosts, sites, devices, internet metrics, SD-WAN, and what a key can reach.

## What siteline leaves out

- **UniFi Network's and Protect's private APIs,** which their web interfaces use.
- **UniFi Access, InnerSpace and the other applications.**
- **Writes to Site Manager,** which its API doesn't offer.

## Using a newer UniFi Network

A newer version mostly works. Until siteline adds them, new fields are dropped and new kinds decode to `Other...` models. See [Fields siteline doesn't know](models.md#fields-siteline-doesnt-know).

> [!NOTE]
> Python 3.13 and later refuse a console's certificate under their strict checks. `console_key()` and `console_certificate()` handle that.

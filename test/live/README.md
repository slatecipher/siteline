# Live tests

Read-only checks against a real UniFi console: every list the Integration
API offers, and the details of every device (and its statistics), client,
network, WiFi network, firewall zone and firewall policy, one test each.
Each is fetched raw and typed, and compared, so a field siteline doesn't
declare or decodes wrongly shows up; each item is also fetched through its
typed endpoint, such as `api.devices.get()`.

The items are listed while pytest collects the tests, through the same
client, so collecting makes GET requests too.

They make **GET requests only**, and nothing in the client enforces it: the
only client they use is made by `live_client()` in `conftest.py`, and a live
test must never call a write, an action or `edit`. Review any change to
`test/live/` with that in mind before you run it against your console.

First, once, pin the console's key, and check it's your console's before
you trust it:

```sh
uv run siteline trust 192.168.1.1
```

Compare the printed fingerprint with the certificate in UniFi OS's
settings (or run it on a network you trust), then keep the `Key pin` it
printed, such as in your shell's environment or a password manager. Don't
fetch the pin in the same command that runs the tests: that trusts whatever
answers at test time, which is what the pin is there to prevent.

Then run them:

```sh
export UNIFI_KEY_PIN=...   # the pin you checked
UNIFI_HOST=192.168.1.1 UNIFI_API_KEY=... make test-live
```

- `UNIFI_HOST`: the console's address; `UNIFI_PORT` too, if it isn't 443.
- `UNIFI_API_KEY`: an API key from the console's UniFi Network
  application (Settings, Control Plane, Integrations). Keep it out of the
  repository and your shell history, such as by reading it from a password
  manager.
- `UNIFI_KEY_PIN` (optional): the pin you checked. Without it, the
  certificate must be one the system trusts.

Without the first two, the tests are skipped. `make test` never runs them.

## Site Manager

`test_site_manager_live.py` reads UniFi Site Manager at `api.ui.com`, with
`UNIFI_SITE_MANAGER_KEY` alone: a key from unifi.ui.com (Settings, API
Keys), Read Only for Site Manager. About a dozen GET requests, each list
capped at 5 pages; it never sends the ISP query, a POST.

```sh
UNIFI_SITE_MANAGER_KEY=... uv run pytest test/live/test_site_manager_live.py --no-cov -p no:cacheprovider -v
```

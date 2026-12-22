# Models

Requests and answers are Pydantic models, in `siteline.network.models`. They're generated from UniFi Network 11.1.65's spec, and named for reading, such as `AdoptedDeviceDetails` and `Page[ClientOverview]`.

## Reading a model

A model's fields have Python names, and take the API's camelCase names too. Each dumps with the API's names, and keeps whole units in its names, such as `data_usage_limit_mbytes`.

- **Times** are `datetime`s, in UTC. The API sends nanoseconds, and Python keeps microseconds.
- **Fields with known values,** such as a device's `state`, also take any other string. A value a newer UniFi Network adds then decodes rather than failing.

## Creating something

To create something, pass a model to `create()`. Where the API has kinds of a thing, the class you pick sets the kind:

<!-- docs_src/models/create.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network.models import UnmanagedNetworkCreateUpdate

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    network = UnmanagedNetworkCreateUpdate(
        name="Cameras", enabled=True, vlan_id=30
    )  # sets `management`
    created = api.networks.create(site.id, network)
    print(created.id)
```

## Telling kinds apart

To handle each kind of a thing, such as wired and wireless clients, match on the answer's class. Each answer decodes to the class its tag names:

<!-- docs_src/models/kinds.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network.models import IotOptimizedWifiBroadcastDetail, StandardWifiBroadcastDetail

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    for overview in api.wifi.iter(site.id):
        match api.wifi.get(site.id, overview.id):
            case StandardWifiBroadcastDetail(name=name, band_steering_enabled=steering):
                print(f"{name}: band steering {'on' if steering else 'off'}")
            case IotOptimizedWifiBroadcastDetail(name=name):
                print(f"{name}: IoT")
            case other:  # a kind of WiFi network siteline doesn't know yet
                print(f"{other.type}: unknown kind")
```

A kind siteline doesn't know yet decodes to the union's `Other...` model. It has the tag, and the fields every kind has.

## Changing some settings

To change some settings and keep the rest, use `edit()`, with the changes by field name:

<!-- docs_src/models/edit.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    for network in api.networks.iter(site.id, filter="name.eq('Cameras')"):
        # Fetch the network's settings, move it to VLAN 31, end its DHCP
        # range at .200, and save. Every other setting stays as it was, even
        # one siteline doesn't know.
        edited = api.networks.edit(
            site.id,
            network.id,
            {
                "vlan_id": 31,
                "ipv4_configuration": {
                    "dhcp_configuration": {"ip_address_range": {"stop": "10.31.0.200"}}
                },
            },
        )
        print(edited.vlan_id)
```

It fetches the console's own settings, applies the changes, checks the result and saves it. A setting siteline doesn't know is kept. A nested object is merged into the current one, and a list replaces the current list.

It raises `ValueError` before sending for an unknown name, an invalid result or a masked passphrase.

- Areas: networks, WiFi networks, firewall zones and policies, ACL rules, DNS policies, traffic matching lists.

> [!WARNING]
> `edit()` sends a GET, then a PUT, so a change someone makes between them is overwritten.

## Reading a passphrase

WiFi passphrases are hidden as `**********` in a `repr`, in logs and in AI tools' results. To read one, call `.get_secret_value()`:

<!-- docs_src/models/secrets.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    for overview in api.wifi.iter(site.id):
        wifi = api.wifi.get(site.id, overview.id)
        security = wifi.security_configuration
        passphrase = getattr(security, "passphrase", None)
        print(wifi.name, passphrase)  # **********, until you ask for it
        if passphrase is not None:
            print(passphrase.get_secret_value())
```

They're `pydantic.SecretStr`, and personal WiFi passwords are too. Set one with a plain `str`. Requests send them in full. Voucher codes are plain strings, since printing them is the point.

> [!NOTE]
> Personal data siteline only reads, such as a Site Manager host's owner, is `Redacted[T]`. It's hidden the same way, but no request ever sends it. See [Hiding a host's private fields](site-manager.md#hiding-a-hosts-private-fields).

## Fields siteline doesn't know

A model drops a field it doesn't declare, such as one a newer UniFi Network adds. Models are also AI tools' results, and an unknown field could be a new secret. siteline's tests compare real answers with the models, so a new field gets noticed, and declared in a release.

> [!WARNING]
> `update()` replaces every setting, so a model is no safe start for it. A setting the model doesn't declare isn't sent, and goes back to its default. Use `edit()`, and keep siteline up to date with your consoles: `siteline.NETWORK_VERSIONS` names the version its models come from.

# Lists and filters

Every list in the API comes a page at a time. Each area has `list` for one page, and `iter` for every item.

## Finding a site

Most methods take a site's ID, a `uuid.UUID`. To get it, use `api.sites.default()` or `api.sites.find()`:

<!-- docs_src/lists/sites.py -->
```python
import os

from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    home = api.sites.default()  # the site every console has
    office = api.sites.find("Office")  # by the name the UniFi interface shows
    print(home.id, office.id)
```

Either raises `LookupError` when it finds no site.

> [!NOTE]
> The string `default` isn't a site ID, and the console answers 400 to it. Use `api.sites.default().id`.

## Reading a page

To read one page, call `list` with a `limit` from 0 to 200:

<!-- docs_src/lists/pages.py -->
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
    page = api.clients.list(site.id, limit=50)
    print(f"{page.count} of {page.total_count} clients")
    following = api.clients.list(site.id, offset=page.offset + page.count, limit=50)
```

It returns a `Page`:

- **`data`** holds the items.
- **`count`** is how many are on this page.
- **`total_count`** is how many match in all.

Without `limit`, the console sends 25 items.

> [!NOTE]
> Vouchers allow a `limit` up to 1000, and send 100 by default. siteline refuses a larger `limit` before sending, since the console would cap it silently.

## Reading every item

To go through every item, use `iter`, which fetches pages as you go:

<!-- docs_src/lists/every.py -->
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
    for client in api.clients.iter(site.id):  # fetches pages as you go
        print(client.name, client.ip_address)
```

Each page starts after the items received so far. The last page is empty, so `iter` sends one request more than the pages it found.

## Counting without the items

To count items cheaply, pass `limit=0`. The console sends `total_count` and no items:

<!-- docs_src/lists/count.py -->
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
    print(api.devices.list(site.id, limit=0).total_count, "devices")
```

## Filtering a list

To fetch only some items, pass `filter=` in UniFi's syntax, `property.function(values)`:

<!-- docs_src/lists/filter_text.py -->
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
    aps = api.devices.list(site.id, filter="features.contains('accessPoint')")
    online = api.devices.list(site.id, filter="and(state.eq('ONLINE'), name.like('AP-*'))")
```

Properties are the API's names, in camelCase, with dots for nested ones, such as `access.type`. Each `list` method's docstring names the properties it filters on.

`and(...)`, `or(...)` and `not(...)` combine expressions. A filter the console can't parse is a 400, with the code `api.request.invalid-filter`.

## Building a filter

To build a filter in Python, with the quoting done for you, use `field()`, from `siteline.network.filters`:

<!-- docs_src/lists/filter_builder.py -->
```python
import datetime as dt
import os

from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network.filters import field

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    down = field("state").in_("OFFLINE", "PENDING_ADOPTION")  # `in` takes its values flat
    print(api.devices.list(site.id, filter=down, limit=0).total_count, "devices down")

    recent = field("connectedAt").ge(dt.datetime.now(dt.UTC) - dt.timedelta(hours=1))
    for client in api.clients.iter(site.id, filter=recent & ~field("type").eq("VPN")):
        print(client.name)
```

`&`, `|` and `~` combine filters. A filter is a `str`, so it goes anywhere a filter does.

| UniFi function | Builder | Example |
|---|---|---|
| `eq`, `ne` | `.eq(v)`, `.ne(v)` | `state.eq('ONLINE')` |
| `gt`, `ge`, `lt`, `le` | `.gt(v)`, `.ge(v)`, `.lt(v)`, `.le(v)` | `vlanId.ge(10)` |
| `like` | `.like(pattern)` | `name.like('AP-*')`, where `*` is any text and `.` one character |
| `in`, `notIn` | `.in_(a, b)`, `.not_in(a, b)` | `state.in('ONLINE', 'OFFLINE')`, flat, with no brackets |
| `isNull`, `isNotNull` | `.is_null()`, `.is_not_null()` | `name.isNotNull()` |
| `isEmpty`, `contains`, `containsAny`, `containsAll`, `containsExactly` | `.is_empty()`, `.contains(v)`, and so on | `features.contains('switching')` |
| `and`, `or`, `not` | `a & b`, `a \| b`, `~a` | `and(a, b)` |

> [!TIP]
> Written by hand, a string goes in single quotes, with a quote inside doubled, as in `'Bob''s'`. Numbers, `true`, `false` and UUIDs go bare. Dates look like `2026-12-31`, and times like `2026-12-31T23:59:00Z`.

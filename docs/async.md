# Async clients

`AsyncUniFiNetwork` and `AsyncUniFiSiteManager` have every method of their sync clients, as coroutines, and the same constructors.

## Fetching several things at once

To send requests concurrently, await them together with `asyncio.gather()`:

<!-- docs_src/async_clients/concurrent.py -->
```python
import asyncio
import os

from siteline import ApiKey, AsyncUniFiNetwork, console_key


async def main() -> None:
    api = AsyncUniFiNetwork.local(
        "192.168.1.1",
        auth=ApiKey(os.environ["UNIFI_API_KEY"]),
        verify=console_key(os.environ["UNIFI_KEY_PIN"]),
    )
    async with api:
        site = await api.sites.default()
        devices = [device async for device in await api.devices.iter(site.id)]
        statistics = await asyncio.gather(
            *(api.devices.statistics(site.id, device.id) for device in devices)
        )
        for device, stats in zip(devices, statistics, strict=True):
            print(device.name, stats.uptime_sec)


asyncio.run(main())
```

`iter` is awaited first, then iterated, as in `async for device in await api.devices.iter(site_id)`.

> [!NOTE]
> Through the cloud connector, keep concurrency modest. It allows 100 requests a minute for each console.

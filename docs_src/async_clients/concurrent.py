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

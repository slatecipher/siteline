"""The account's SD-WAN configurations, under `/sd-wan-configs`."""

from clientx import AsyncResource, Resource, method

from siteline.site_manager._resources._common import data
from siteline.site_manager.models import SdWanConfig, SdWanConfigOverview, SdWanStatus


class SdWan(Resource, prefix="/sd-wan-configs", tags=["sd_wan"]):
    """SD-WAN: site-to-site tunnels between the account's consoles."""

    @method.get("/{config_id}", decoder=data(SdWanConfig))
    def get(self, config_id: str) -> SdWanConfig:
        """Fetch one SD-WAN configuration: its hubs, spokes and settings.

        Args:
            config_id: The configuration's ID, from `sd_wan_list`.
        """
        ...

    @method.get("/{config_id}/status", decoder=data(SdWanStatus))
    def status(self, config_id: str) -> SdWanStatus:
        """Fetch how an SD-WAN configuration is doing, per hub and spoke.

        Each hub and spoke has its WANs' latency, whether its settings were
        applied, errors and warnings, and a spoke its tunnels to each hub.

        Args:
            config_id: The configuration's ID, from `sd_wan_list`.
        """
        ...

    @method.get(decoder=data(list[SdWanConfigOverview]))
    def list(self) -> list[SdWanConfigOverview]:
        """List the account's SD-WAN configurations, by name and type.

        Most accounts have none, an empty list.
        """
        ...


class AsyncSdWan(AsyncResource, prefix="/sd-wan-configs", tags=["sd_wan"]):
    """SD-WAN: site-to-site tunnels between the account's consoles."""

    @method.get("/{config_id}", decoder=data(SdWanConfig))
    async def get(self, config_id: str) -> SdWanConfig:
        """Fetch one SD-WAN configuration: its hubs, spokes and settings.

        Args:
            config_id: The configuration's ID, from `sd_wan_list`.
        """
        ...

    @method.get("/{config_id}/status", decoder=data(SdWanStatus))
    async def status(self, config_id: str) -> SdWanStatus:
        """Fetch how an SD-WAN configuration is doing, per hub and spoke.

        Each hub and spoke has its WANs' latency, whether its settings were
        applied, errors and warnings, and a spoke its tunnels to each hub.

        Args:
            config_id: The configuration's ID, from `sd_wan_list`.
        """
        ...

    @method.get(decoder=data(list[SdWanConfigOverview]))
    async def list(self) -> list[SdWanConfigOverview]:
        """List the account's SD-WAN configurations, by name and type.

        Most accounts have none, an empty list.
        """
        ...

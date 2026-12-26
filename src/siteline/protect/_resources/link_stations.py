"""Link stations, the gateways of Protect's wireless sensors."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import LinkStation, LinkStationPatch


class LinkStations(Resource, prefix="/link-stations", tags=["link_stations"]):
    """Link stations, the gateways of Protect's wireless sensors."""

    @method.get("/{link_station_id}")
    def get(self, link_station_id: str) -> LinkStation:
        """Fetch one link station, a gateway for wireless devices.

        It has its state, its Thread network and the devices on it. Use it to
        check one whose ID you have; `link_stations_list` returns the same for
        every one. An alarm hub isn't among them: use `alarm_hubs_get`.

        Args:
            link_station_id: The link station's ID, from the link station list.
        """
        ...

    @method.patch("/{link_station_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, link_station_id: str, changes: Annotated[LinkStationPatch, Json()]) -> LinkStation:
        """Change some of the link station's settings, and keep the rest.

        Only the settings given change. It returns the link station as it is
        now.

        Args:
            link_station_id: The link station's ID, from the link station list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    def list(self) -> list[LinkStation]:
        """List every link station of the console's Protect.

        Each has its state, its Thread network and the devices on it.
        """
        ...


class AsyncLinkStations(AsyncResource, prefix="/link-stations", tags=["link_stations"]):
    """Link stations, the gateways of Protect's wireless sensors."""

    @method.get("/{link_station_id}")
    async def get(self, link_station_id: str) -> LinkStation:
        """Fetch one link station, a gateway for wireless devices.

        It has its state, its Thread network and the devices on it. Use it to
        check one whose ID you have; `link_stations_list` returns the same for
        every one. An alarm hub isn't among them: use `alarm_hubs_get`.

        Args:
            link_station_id: The link station's ID, from the link station list.
        """
        ...

    @method.patch("/{link_station_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, link_station_id: str, changes: Annotated[LinkStationPatch, Json()]) -> LinkStation:
        """Change some of the link station's settings, and keep the rest.

        Only the settings given change. It returns the link station as it is
        now.

        Args:
            link_station_id: The link station's ID, from the link station list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    async def list(self) -> list[LinkStation]:
        """List every link station of the console's Protect.

        Each has its state, its Thread network and the devices on it.
        """
        ...

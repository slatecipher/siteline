"""UniFi devices, adopted and pending adoption."""

from collections.abc import AsyncIterator, Iterator
from typing import Annotated, Literal
from uuid import UUID

from clientx import AsyncResource, Json, Resource, method
from clientx.paging import Offset as OffsetPaging
from clientx.tools import tool

from siteline._constants import ADDS, CHANGES
from siteline.network._resources._common import SEND_GIVEN, Filter, Limit, Offset, PageSize
from siteline.network.models import AdoptedDeviceDetails, AdoptedDeviceOverview, DeviceStatistics, Page, PendingDevice

_MAC = Annotated[str, Json(alias="macAddress")]


class PendingDevices(Resource, prefix="/pending-devices", tags=["devices"]):
    """Devices waiting to be adopted, on the whole console."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> Iterator[PendingDevice]:  # noqa: A002
        """Yield every device waiting for adoption, fetching pages as needed.

        Args:
            filter: A filter expression, such as `model.eq('U6 Mesh')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[PendingDevice]:
        """List the devices waiting to be adopted, on any site of the console.

        A new UniFi device on the network shows up here until it's adopted,
        with the sites it can be adopted into. Adopt one with the devices'
        adopt tool.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `macAddress`, `ipAddress`,
                `model`, `state`, `supported`, `firmwareVersion`,
                `firmwareUpdatable` or `features`, such as
                `model.eq('U6 Mesh')`.
        """
        ...


class Devices(Resource, prefix="/sites/{site_id}/devices", tags=["devices"]):
    """The site's adopted UniFi devices: gateways, switches, access points."""

    pending = PendingDevices()

    @method.get("/{device_id}")
    def get(self, site_id: UUID, device_id: UUID) -> AdoptedDeviceDetails:
        """Fetch one adopted device: model, firmware, state, ports, radios.

        Use it for what `devices_list` leaves out: the details of each port and
        radio, and the device it's connected through (`uplink`). For its load,
        uptime and traffic, use `devices_statistics`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        ...

    @method.get("/{device_id}/statistics/latest")
    def statistics(self, site_id: UUID, device_id: UUID) -> DeviceStatistics:
        """Fetch a device's latest statistics: uptime, load, CPU, traffic.

        The figures are from the device's last heartbeat, every few seconds
        to a minute; `next_heartbeat_at` says when the next one is due.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_GIVEN)
    def adopt(
        self,
        site_id: UUID,
        mac_address: _MAC,
        ignore_device_limit: Annotated[bool, Json(alias="ignoreDeviceLimit")] = False,
    ) -> AdoptedDeviceDetails:
        """Adopt a device waiting for adoption into the site.

        Find it among the pending devices first. The console provisions it
        with the site's settings, which can take a minute or two; until then
        its state isn't `ONLINE`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            mac_address: The device's MAC address, lowercase with colons, such
                as `aa:bb:cc:dd:ee:ff`.
            ignore_device_limit: `true` to adopt it even if the console has
                reached the number of devices it supports.
        """
        ...

    @method.delete("/{device_id}", tool_options=CHANGES)
    def remove(self, site_id: UUID, device_id: UUID) -> None:
        """Remove (forget) a device, resetting it if it's online.

        An online device goes back to factory defaults and disconnects
        whatever relies on it: its clients, or everything behind a switch or
        gateway. To bring it back, adopt it again.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        ...

    # Raw requests for the actions below, which ClientX keeps out of AI tools
    # for their private names: the tools are the methods with one action each.
    @method.post("/{device_id}/actions", dump_options=SEND_GIVEN)
    def _act(self, site_id: UUID, device_id: UUID, action: Annotated[Literal["RESTART"], Json()]) -> None: ...

    @method.post("/{device_id}/interfaces/ports/{port_idx}/actions", dump_options=SEND_GIVEN)
    def _act_on_port(
        self, site_id: UUID, device_id: UUID, port_idx: int, action: Annotated[Literal["POWER_CYCLE"], Json()]
    ) -> None: ...

    @tool(destructive=True, idempotent=False)
    def restart(self, site_id: UUID, device_id: UUID) -> None:
        """Restart (reboot) a device.

        It goes offline for a minute or two, and so does whatever relies on
        it: its clients, or everything behind a switch or gateway. Calling
        it again restarts it again.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        self._act(site_id, device_id, "RESTART")

    @tool(destructive=True, idempotent=False)
    def power_cycle_port(self, site_id: UUID, device_id: UUID, port_idx: int) -> None:
        """Cut a switch port's PoE power briefly, rebooting what it powers.

        For a camera, access point or phone that hangs: it loses power, then
        starts again. The port must supply PoE. Calling it again cycles the
        power again.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The switch's ID, from the device list.
            port_idx: The port's number, as the device's `interfaces.ports`
                list gives it in `idx`, such as `5`.
        """
        self._act_on_port(site_id, device_id, port_idx, "POWER_CYCLE")

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> Iterator[AdoptedDeviceOverview]:
        """Yield every adopted device of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `state.eq('ONLINE')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[AdoptedDeviceOverview]:
        """List the site's adopted devices, a page at a time.

        Each has its ID, name, model, MAC and IP address, state (such as
        `ONLINE`), firmware, and what it does (`features`: `switching`,
        `accessPoint`, `gateway`). A gateway may list only `switching`: tell
        it by its `model`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `macAddress`,
                `ipAddress`, `name`, `model`, `state`, `supported`,
                `firmwareVersion`, `firmwareUpdatable`, `features` or
                `interfaces`, such as `and(state.eq('ONLINE'),
                features.contains('accessPoint'))`.
        """
        ...


class AsyncPendingDevices(AsyncResource, prefix="/pending-devices", tags=["devices"]):
    """Devices waiting to be adopted, on the whole console."""

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(self, *, filter: Filter = None, limit: PageSize = 200) -> AsyncIterator[PendingDevice]:  # noqa: A002
        """Yield every device waiting for adoption, fetching pages as needed.

        Args:
            filter: A filter expression, such as `model.eq('U6 Mesh')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(
        self,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[PendingDevice]:
        """List the devices waiting to be adopted, on any site of the console.

        A new UniFi device on the network shows up here until it's adopted,
        with the sites it can be adopted into. Adopt one with the devices'
        adopt tool.

        Args:
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `macAddress`, `ipAddress`,
                `model`, `state`, `supported`, `firmwareVersion`,
                `firmwareUpdatable` or `features`, such as
                `model.eq('U6 Mesh')`.
        """
        ...


class AsyncDevices(AsyncResource, prefix="/sites/{site_id}/devices", tags=["devices"]):
    """The site's adopted UniFi devices: gateways, switches, access points."""

    pending = AsyncPendingDevices()

    @method.get("/{device_id}")
    async def get(self, site_id: UUID, device_id: UUID) -> AdoptedDeviceDetails:
        """Fetch one adopted device: model, firmware, state, ports, radios.

        Use it for what `devices_list` leaves out: the details of each port and
        radio, and the device it's connected through (`uplink`). For its load,
        uptime and traffic, use `devices_statistics`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        ...

    @method.get("/{device_id}/statistics/latest")
    async def statistics(self, site_id: UUID, device_id: UUID) -> DeviceStatistics:
        """Fetch a device's latest statistics: uptime, load, CPU, traffic.

        The figures are from the device's last heartbeat, every few seconds
        to a minute; `next_heartbeat_at` says when the next one is due.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_GIVEN)
    async def adopt(
        self,
        site_id: UUID,
        mac_address: _MAC,
        ignore_device_limit: Annotated[bool, Json(alias="ignoreDeviceLimit")] = False,
    ) -> AdoptedDeviceDetails:
        """Adopt a device waiting for adoption into the site.

        Find it among the pending devices first. The console provisions it
        with the site's settings, which can take a minute or two; until then
        its state isn't `ONLINE`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            mac_address: The device's MAC address, lowercase with colons, such
                as `aa:bb:cc:dd:ee:ff`.
            ignore_device_limit: `true` to adopt it even if the console has
                reached the number of devices it supports.
        """
        ...

    @method.delete("/{device_id}", tool_options=CHANGES)
    async def remove(self, site_id: UUID, device_id: UUID) -> None:
        """Remove (forget) a device, resetting it if it's online.

        An online device goes back to factory defaults and disconnects
        whatever relies on it: its clients, or everything behind a switch or
        gateway. To bring it back, adopt it again.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        ...

    # Raw requests for the actions below, which ClientX keeps out of AI tools
    # for their private names: the tools are the methods with one action each.
    @method.post("/{device_id}/actions", dump_options=SEND_GIVEN)
    async def _act(self, site_id: UUID, device_id: UUID, action: Annotated[Literal["RESTART"], Json()]) -> None: ...

    @method.post("/{device_id}/interfaces/ports/{port_idx}/actions", dump_options=SEND_GIVEN)
    async def _act_on_port(
        self, site_id: UUID, device_id: UUID, port_idx: int, action: Annotated[Literal["POWER_CYCLE"], Json()]
    ) -> None: ...

    @tool(destructive=True, idempotent=False)
    async def restart(self, site_id: UUID, device_id: UUID) -> None:
        """Restart (reboot) a device.

        It goes offline for a minute or two, and so does whatever relies on
        it: its clients, or everything behind a switch or gateway. Calling
        it again restarts it again.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The device's ID, from the device list.
        """
        await self._act(site_id, device_id, "RESTART")

    @tool(destructive=True, idempotent=False)
    async def power_cycle_port(self, site_id: UUID, device_id: UUID, port_idx: int) -> None:
        """Cut a switch port's PoE power briefly, rebooting what it powers.

        For a camera, access point or phone that hangs: it loses power, then
        starts again. The port must supply PoE. Calling it again cycles the
        power again.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            device_id: The switch's ID, from the device list.
            port_idx: The port's number, as the device's `interfaces.ports`
                list gives it in `idx`, such as `5`.
        """
        await self._act_on_port(site_id, device_id, port_idx, "POWER_CYCLE")

    @method.get(paginate=OffsetPaging(param="offset", items="data"))
    async def iter(
        self,
        site_id: UUID,
        *,
        filter: Filter = None,  # noqa: A002
        limit: PageSize = 200,
    ) -> AsyncIterator[AdoptedDeviceOverview]:
        """Yield every adopted device of the site, fetching pages as needed.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            filter: A filter expression, such as `state.eq('ONLINE')`.
            limit: Items per request, 1 to 200.
        """
        ...

    @method.get()
    async def list(
        self,
        site_id: UUID,
        *,
        offset: Offset = None,
        limit: Limit = None,
        filter: Filter = None,  # noqa: A002
    ) -> Page[AdoptedDeviceOverview]:
        """List the site's adopted devices, a page at a time.

        Each has its ID, name, model, MAC and IP address, state (such as
        `ONLINE`), firmware, and what it does (`features`: `switching`,
        `accessPoint`, `gateway`). A gateway may list only `switching`: tell
        it by its `model`.

        Args:
            site_id: The site's ID: a UUID from `sites_list`, not `default`.
            offset: Items to skip: for the next page, this page's `offset` plus
                its `count`.
            limit: Items per page, 0 to 200; 25 if left out. 0 returns only
                `total_count`, the number that match.
            filter: A UniFi filter expression on `id`, `macAddress`,
                `ipAddress`, `name`, `model`, `state`, `supported`,
                `firmwareVersion`, `firmwareUpdatable`, `features` or
                `interfaces`, such as `and(state.eq('ONLINE'),
                features.contains('accessPoint'))`.
        """
        ...

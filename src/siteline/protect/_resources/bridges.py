"""Bridges, which connect wireless Protect devices to the console."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import Bridge, BridgePatch


class Bridges(Resource, prefix="/bridges", tags=["bridges"]):
    """Bridges, which connect wireless Protect devices to the console."""

    @method.get("/{bridge_id}")
    def get(self, bridge_id: str) -> Bridge:
        """Fetch one bridge.

        It has its state and the devices it connects.

        Args:
            bridge_id: The bridge's ID, from the bridge list.
        """
        ...

    @method.patch("/{bridge_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, bridge_id: str, changes: Annotated[BridgePatch, Json()]) -> Bridge:
        """Rename a bridge.

        Its name is the only setting that can be changed here. It returns the
        bridge as it is now. To see the devices it connects, use `bridges_get`.

        Args:
            bridge_id: The bridge's ID, from the bridge list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    def list(self) -> list[Bridge]:
        """List every bridge of the console's Protect.

        Each has its state and the devices it connects.
        """
        ...


class AsyncBridges(AsyncResource, prefix="/bridges", tags=["bridges"]):
    """Bridges, which connect wireless Protect devices to the console."""

    @method.get("/{bridge_id}")
    async def get(self, bridge_id: str) -> Bridge:
        """Fetch one bridge.

        It has its state and the devices it connects.

        Args:
            bridge_id: The bridge's ID, from the bridge list.
        """
        ...

    @method.patch("/{bridge_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, bridge_id: str, changes: Annotated[BridgePatch, Json()]) -> Bridge:
        """Rename a bridge.

        Its name is the only setting that can be changed here. It returns the
        bridge as it is now. To see the devices it connects, use `bridges_get`.

        Args:
            bridge_id: The bridge's ID, from the bridge list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    async def list(self) -> list[Bridge]:
        """List every bridge of the console's Protect.

        Each has its state and the devices it connects.
        """
        ...

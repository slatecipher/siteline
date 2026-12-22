"""Key fobs, whose buttons arm and disarm the alarm."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import Fob, FobPatch


class Fobs(Resource, prefix="/fobs", tags=["fobs"]):
    """Key fobs, whose buttons arm and disarm the alarm."""

    @method.get("/{fob_id}")
    def get(self, fob_id: str) -> Fob:
        """Fetch one fob.

        It has its state, battery and buttons.

        Args:
            fob_id: The fob's ID, from the fob list.
        """
        ...

    @method.patch("/{fob_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, fob_id: str, changes: Annotated[FobPatch, Json()]) -> Fob:
        """Change some of the fob's settings, and keep the rest.

        Only the settings given change. It returns the fob as it is now.

        Args:
            fob_id: The fob's ID, from the fob list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    def list(self) -> list[Fob]:
        """List every fob of the console's Protect.

        Each has its state, battery and buttons.
        """
        ...


class AsyncFobs(AsyncResource, prefix="/fobs", tags=["fobs"]):
    """Key fobs, whose buttons arm and disarm the alarm."""

    @method.get("/{fob_id}")
    async def get(self, fob_id: str) -> Fob:
        """Fetch one fob.

        It has its state, battery and buttons.

        Args:
            fob_id: The fob's ID, from the fob list.
        """
        ...

    @method.patch("/{fob_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, fob_id: str, changes: Annotated[FobPatch, Json()]) -> Fob:
        """Change some of the fob's settings, and keep the rest.

        Only the settings given change. It returns the fob as it is now.

        Args:
            fob_id: The fob's ID, from the fob list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    async def list(self) -> list[Fob]:
        """List every fob of the console's Protect.

        Each has its state, battery and buttons.
        """
        ...

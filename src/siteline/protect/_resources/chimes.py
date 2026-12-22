"""Chimes, which ring when a doorbell is pressed."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import Chime, ChimePatch


class Chimes(Resource, prefix="/chimes", tags=["chimes"]):
    """Chimes, which ring when a doorbell is pressed."""

    @method.get("/{chime_id}")
    def get(self, chime_id: str) -> Chime:
        """Fetch one chime.

        It has its state, volume, ring settings and the doorbells it rings for.

        Args:
            chime_id: The chime's ID, from the chime list.
        """
        ...

    @method.patch("/{chime_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, chime_id: str, changes: Annotated[ChimePatch, Json()]) -> Chime:
        """Change some of the chime's settings, and keep the rest.

        Only the settings given change. It returns the chime as it is now.

        Args:
            chime_id: The chime's ID, from the chime list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    def list(self) -> list[Chime]:
        """List every chime of the console's Protect.

        Each has its state, volume, ring settings and the doorbells it rings
        for.
        """
        ...


class AsyncChimes(AsyncResource, prefix="/chimes", tags=["chimes"]):
    """Chimes, which ring when a doorbell is pressed."""

    @method.get("/{chime_id}")
    async def get(self, chime_id: str) -> Chime:
        """Fetch one chime.

        It has its state, volume, ring settings and the doorbells it rings for.

        Args:
            chime_id: The chime's ID, from the chime list.
        """
        ...

    @method.patch("/{chime_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, chime_id: str, changes: Annotated[ChimePatch, Json()]) -> Chime:
        """Change some of the chime's settings, and keep the rest.

        Only the settings given change. It returns the chime as it is now.

        Args:
            chime_id: The chime's ID, from the chime list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    async def list(self) -> list[Chime]:
        """List every chime of the console's Protect.

        Each has its state, volume, ring settings and the doorbells it rings
        for.
        """
        ...

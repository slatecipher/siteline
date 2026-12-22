"""Floodlights: their mode, brightness and motion sensing."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import Light, LightPatch


class Lights(Resource, prefix="/lights", tags=["lights"]):
    """Floodlights: their mode, brightness and motion sensing."""

    @method.get("/{light_id}")
    def get(self, light_id: str) -> Light:
        """Fetch one light.

        It has its state, light mode, brightness, PIR sensitivity and when it
        last saw motion.

        Args:
            light_id: The light's ID, from the light list.
        """
        ...

    @method.patch("/{light_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, light_id: str, changes: Annotated[LightPatch, Json()]) -> Light:
        """Change some of the light's settings, and keep the rest.

        Only the settings given change. It returns the light as it is now.

        Args:
            light_id: The light's ID, from the light list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    def list(self) -> list[Light]:
        """List every light of the console's Protect.

        Each has its state, light mode, brightness, PIR sensitivity and when it
        last saw motion.
        """
        ...


class AsyncLights(AsyncResource, prefix="/lights", tags=["lights"]):
    """Floodlights: their mode, brightness and motion sensing."""

    @method.get("/{light_id}")
    async def get(self, light_id: str) -> Light:
        """Fetch one light.

        It has its state, light mode, brightness, PIR sensitivity and when it
        last saw motion.

        Args:
            light_id: The light's ID, from the light list.
        """
        ...

    @method.patch("/{light_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, light_id: str, changes: Annotated[LightPatch, Json()]) -> Light:
        """Change some of the light's settings, and keep the rest.

        Only the settings given change. It returns the light as it is now.

        Args:
            light_id: The light's ID, from the light list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    async def list(self) -> list[Light]:
        """List every light of the console's Protect.

        Each has its state, light mode, brightness, PIR sensitivity and when it
        last saw motion.
        """
        ...

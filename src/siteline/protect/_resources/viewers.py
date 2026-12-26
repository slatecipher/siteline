"""Viewers, which show a live view on a screen."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import Viewer, ViewerPatch


class Viewers(Resource, prefix="/viewers", tags=["viewers"]):
    """Viewers, which show a live view on a screen."""

    @method.get("/{viewer_id}")
    def get(self, viewer_id: str) -> Viewer:
        """Fetch one viewer, a device that shows a live view on a screen.

        It has its state and the ID of the live view it shows: see its cameras
        with `live_views_get`, or change it with `viewers_edit`. `viewers_list`
        returns the same for every viewer.

        Args:
            viewer_id: The viewer's ID, from the viewer list.
        """
        ...

    @method.patch("/{viewer_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, viewer_id: str, changes: Annotated[ViewerPatch, Json()]) -> Viewer:
        """Change some of the viewer's settings, and keep the rest.

        Only the settings given change. It returns the viewer as it is now.

        Args:
            viewer_id: The viewer's ID, from the viewer list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    def list(self) -> list[Viewer]:
        """List every viewer of the console's Protect.

        Each has its state and the live view it shows.
        """
        ...


class AsyncViewers(AsyncResource, prefix="/viewers", tags=["viewers"]):
    """Viewers, which show a live view on a screen."""

    @method.get("/{viewer_id}")
    async def get(self, viewer_id: str) -> Viewer:
        """Fetch one viewer, a device that shows a live view on a screen.

        It has its state and the ID of the live view it shows: see its cameras
        with `live_views_get`, or change it with `viewers_edit`. `viewers_list`
        returns the same for every viewer.

        Args:
            viewer_id: The viewer's ID, from the viewer list.
        """
        ...

    @method.patch("/{viewer_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, viewer_id: str, changes: Annotated[ViewerPatch, Json()]) -> Viewer:
        """Change some of the viewer's settings, and keep the rest.

        Only the settings given change. It returns the viewer as it is now.

        Args:
            viewer_id: The viewer's ID, from the viewer list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    async def list(self) -> list[Viewer]:
        """List every viewer of the console's Protect.

        Each has its state and the live view it shows.
        """
        ...

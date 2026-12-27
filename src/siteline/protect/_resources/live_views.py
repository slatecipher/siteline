"""Live views: layouts of cameras, shown in Protect and on viewers."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import ADDS, CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import Liveview, LiveViewCreate, LiveViewPatch


class LiveViews(Resource, prefix="/liveviews", tags=["live_views"]):
    """Live views: layouts of cameras, shown in Protect and on viewers."""

    @method.get("/{live_view_id}")
    def get(self, live_view_id: str) -> Liveview:
        """Fetch one live view: its name, layout and the cameras in each slot.

        Args:
            live_view_id: The live view's ID, from the live view list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, live_view: Annotated[LiveViewCreate, Json()]) -> Liveview:
        """Create a live view: a grid of cameras to watch together.

        People see it in Protect, or on a viewer, a device that shows a live
        view on a screen: choose which with `viewers_edit`. Each slot shows a
        camera, or cycles through several. Protect requires an `id` and an
        `owner`, a user's ID, but doesn't document whether it keeps the `id`
        given: use the one returned. To change a live view, use
        `live_views_edit`. No tool deletes one.

        Args:
            live_view: Its name, layout (the number of slots) and the cameras
                in each slot.
        """
        ...

    @method.patch("/{live_view_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, live_view_id: str, changes: Annotated[LiveViewPatch, Json()]) -> Liveview:
        """Change some of a live view's settings, and keep the rest.

        Only the settings given change. It returns the live view as it is now.

        Args:
            live_view_id: The live view's ID, from the live view list.
            changes: The settings to change, such as `name` or `slots`.
        """
        ...

    @method.get()
    def list(self) -> list[Liveview]:
        """List every live view, with its layout and each slot's cameras."""
        ...


class AsyncLiveViews(AsyncResource, prefix="/liveviews", tags=["live_views"]):
    """Live views: layouts of cameras, shown in Protect and on viewers."""

    @method.get("/{live_view_id}")
    async def get(self, live_view_id: str) -> Liveview:
        """Fetch one live view: its name, layout and the cameras in each slot.

        Args:
            live_view_id: The live view's ID, from the live view list.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, live_view: Annotated[LiveViewCreate, Json()]) -> Liveview:
        """Create a live view: a grid of cameras to watch together.

        People see it in Protect, or on a viewer, a device that shows a live
        view on a screen: choose which with `viewers_edit`. Each slot shows a
        camera, or cycles through several. Protect requires an `id` and an
        `owner`, a user's ID, but doesn't document whether it keeps the `id`
        given: use the one returned. To change a live view, use
        `live_views_edit`. No tool deletes one.

        Args:
            live_view: Its name, layout (the number of slots) and the cameras
                in each slot.
        """
        ...

    @method.patch("/{live_view_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, live_view_id: str, changes: Annotated[LiveViewPatch, Json()]) -> Liveview:
        """Change some of a live view's settings, and keep the rest.

        Only the settings given change. It returns the live view as it is now.

        Args:
            live_view_id: The live view's ID, from the live view list.
            changes: The settings to change, such as `name` or `slots`.
        """
        ...

    @method.get()
    async def list(self) -> list[Liveview]:
        """List every live view, with its layout and each slot's cameras."""
        ...

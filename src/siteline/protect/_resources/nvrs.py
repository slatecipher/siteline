"""The console's recorder (NVR), under `/nvrs`."""

from clientx import AsyncResource, Resource, method

from siteline.protect.models import Nvr


class Nvrs(Resource, prefix="/nvrs", tags=["nvrs"]):
    """The console's network video recorder (NVR)."""

    @method.get()
    def get(self) -> Nvr:
        """Fetch the recorder (NVR): its name, doorbell messages and arm mode.

        A console has one: there's no ID to give.
        """
        ...


class AsyncNvrs(AsyncResource, prefix="/nvrs", tags=["nvrs"]):
    """The console's network video recorder (NVR)."""

    @method.get()
    async def get(self) -> Nvr:
        """Fetch the recorder (NVR): its name, doorbell messages and arm mode.

        A console has one: there's no ID to give.
        """
        ...

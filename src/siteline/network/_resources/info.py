"""The application's version, under `/info`."""

from clientx import AsyncResource, Resource, method

from siteline.network.models import ApplicationInfo


class Info(Resource, prefix="/info", tags=["info"]):
    """The UniFi Network application itself."""

    @method.get()
    def get(self) -> ApplicationInfo:
        """Fetch the UniFi Network application's version, such as `11.1.61`.

        The cheapest call there is: use it to check that the console answers
        and the API key works.
        """
        ...


class AsyncInfo(AsyncResource, prefix="/info", tags=["info"]):
    """The UniFi Network application itself."""

    @method.get()
    async def get(self) -> ApplicationInfo:
        """Fetch the UniFi Network application's version, such as `11.1.61`.

        The cheapest call there is: use it to check that the console answers
        and the API key works.
        """
        ...

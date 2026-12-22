"""The Protect application's version, under `/meta/info`."""

from clientx import AsyncResource, Resource, method

from siteline.protect.models import ApplicationInfo


class Info(Resource, prefix="/meta/info", tags=["info"]):
    """The UniFi Protect application itself."""

    @method.get()
    def get(self) -> ApplicationInfo:
        """Fetch the UniFi Protect application's version, such as `7.4.119`.

        The cheapest call there is: use it to check that the console answers
        and the API key works.
        """
        ...


class AsyncInfo(AsyncResource, prefix="/meta/info", tags=["info"]):
    """The UniFi Protect application itself."""

    @method.get()
    async def get(self) -> ApplicationInfo:
        """Fetch the UniFi Protect application's version, such as `7.4.119`.

        The cheapest call there is: use it to check that the console answers
        and the API key works.
        """
        ...

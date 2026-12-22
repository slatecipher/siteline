"""Protect's users and UniFi Identity's users."""

from clientx import AsyncResource, Resource, method

from siteline.protect.models import IdentityUser, User


class Users(Resource, prefix="/users", tags=["users"]):
    """Protect's users: the people who sign in to Protect."""

    @method.get("/{user_id}")
    def get(self, user_id: str) -> User:
        """Fetch one Protect user.

        Names and emails come back masked.

        Args:
            user_id: The user's ID, from the user list.
        """
        ...

    @method.get()
    def list(self) -> list[User]:
        """List Protect's users, as many as the API key may see.

        Names and emails come back masked.
        """
        ...


class IdentityUsers(Resource, prefix="/ulp-users", tags=["users"]):
    """UniFi Identity's users with an NFC card or fingerprint enrolled."""

    @method.get("/{user_id}")
    def get(self, user_id: str) -> IdentityUser:
        """Fetch one UniFi Identity user.

        Names and emails come back masked.

        Args:
            user_id: The identity user's ID, from the identity user list.
        """
        ...

    @method.get()
    def list(self) -> list[IdentityUser]:
        """List UniFi Identity's users with an NFC card or fingerprint enrolled.

        Names and emails come back masked.
        """
        ...


class AsyncUsers(AsyncResource, prefix="/users", tags=["users"]):
    """Protect's users: the people who sign in to Protect."""

    @method.get("/{user_id}")
    async def get(self, user_id: str) -> User:
        """Fetch one Protect user.

        Names and emails come back masked.

        Args:
            user_id: The user's ID, from the user list.
        """
        ...

    @method.get()
    async def list(self) -> list[User]:
        """List Protect's users, as many as the API key may see.

        Names and emails come back masked.
        """
        ...


class AsyncIdentityUsers(AsyncResource, prefix="/ulp-users", tags=["users"]):
    """UniFi Identity's users with an NFC card or fingerprint enrolled."""

    @method.get("/{user_id}")
    async def get(self, user_id: str) -> IdentityUser:
        """Fetch one UniFi Identity user.

        Names and emails come back masked.

        Args:
            user_id: The identity user's ID, from the identity user list.
        """
        ...

    @method.get()
    async def list(self) -> list[IdentityUser]:
        """List UniFi Identity's users with an NFC card or fingerprint enrolled.

        Names and emails come back masked.
        """
        ...

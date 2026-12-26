"""Sirens: their settings, and sounding them."""

from typing import Annotated, Literal

from clientx import AsyncResource, Json, Resource, method
from clientx.tools import ToolOptions

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_GIVEN, SEND_SET
from siteline.protect.models import Siren, SirenPatch

# Sounding a siren is heard by everyone nearby: destructive, and again on a
# second call.
_SOUNDS = ToolOptions(read_only=False, destructive=True, idempotent=False)
type _Duration = Annotated[Literal[5, 10, 20, 30] | None, Json()]
type _SirenVolume = Annotated[int | None, Json(ge=1, le=100)]


class Sirens(Resource, prefix="/sirens", tags=["sirens"]):
    """Sirens: their settings, and sounding them."""

    @method.get("/{siren_id}")
    def get(self, siren_id: str) -> Siren:
        """Fetch one siren.

        It has its state, volume, LED and whether it's sounding.

        Args:
            siren_id: The siren's ID, from the siren list.
        """
        ...

    @method.patch("/{siren_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, siren_id: str, changes: Annotated[SirenPatch, Json()]) -> Siren:
        """Change some of the siren's settings, and keep the rest.

        Only the settings given change. It returns the siren as it is now.

        Args:
            siren_id: The siren's ID, from the siren list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{siren_id}/play", tool_options=_SOUNDS, dump_options=SEND_GIVEN)
    def play(self, siren_id: str, duration: _Duration = None) -> None:
        """Sound the siren, at full alarm, for a time.

        Everyone nearby hears it. Calling it again starts it again. Stop it
        early with the stop tool.

        Args:
            siren_id: The siren's ID, from the siren list.
            duration: How long to sound, in seconds: 5, 10, 20 or 30.
        """
        ...

    @method.post("/{siren_id}/stop", tool_options=CHANGES)
    def stop(self, siren_id: str) -> None:
        """Silence a siren that's sounding.

        It stops only this siren. If a speaker is sounding the siren, use
        `speakers_stop_siren`. To disarm the alarm too, use
        `arm_profiles_disarm`.

        Args:
            siren_id: The siren's ID, from the siren list.
        """
        ...

    @method.post("/{siren_id}/test-sound", tool_options=_SOUNDS, dump_options=SEND_GIVEN)
    def test_sound(self, siren_id: str, volume: _SirenVolume = None) -> None:
        """Play the siren's test sound, to check it works.

        It's short, but loud: people nearby hear it.

        Args:
            siren_id: The siren's ID, from the siren list.
            volume: The volume, 1 to 100; the siren's own if left out.
        """
        ...

    @method.get()
    def list(self) -> list[Siren]:
        """List every siren of the console's Protect.

        Each has its state, volume, LED and whether it's sounding.
        """
        ...


class AsyncSirens(AsyncResource, prefix="/sirens", tags=["sirens"]):
    """Sirens: their settings, and sounding them."""

    @method.get("/{siren_id}")
    async def get(self, siren_id: str) -> Siren:
        """Fetch one siren.

        It has its state, volume, LED and whether it's sounding.

        Args:
            siren_id: The siren's ID, from the siren list.
        """
        ...

    @method.patch("/{siren_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, siren_id: str, changes: Annotated[SirenPatch, Json()]) -> Siren:
        """Change some of the siren's settings, and keep the rest.

        Only the settings given change. It returns the siren as it is now.

        Args:
            siren_id: The siren's ID, from the siren list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{siren_id}/play", tool_options=_SOUNDS, dump_options=SEND_GIVEN)
    async def play(self, siren_id: str, duration: _Duration = None) -> None:
        """Sound the siren, at full alarm, for a time.

        Everyone nearby hears it. Calling it again starts it again. Stop it
        early with the stop tool.

        Args:
            siren_id: The siren's ID, from the siren list.
            duration: How long to sound, in seconds: 5, 10, 20 or 30.
        """
        ...

    @method.post("/{siren_id}/stop", tool_options=CHANGES)
    async def stop(self, siren_id: str) -> None:
        """Silence a siren that's sounding.

        It stops only this siren. If a speaker is sounding the siren, use
        `speakers_stop_siren`. To disarm the alarm too, use
        `arm_profiles_disarm`.

        Args:
            siren_id: The siren's ID, from the siren list.
        """
        ...

    @method.post("/{siren_id}/test-sound", tool_options=_SOUNDS, dump_options=SEND_GIVEN)
    async def test_sound(self, siren_id: str, volume: _SirenVolume = None) -> None:
        """Play the siren's test sound, to check it works.

        It's short, but loud: people nearby hear it.

        Args:
            siren_id: The siren's ID, from the siren list.
            volume: The volume, 1 to 100; the siren's own if left out.
        """
        ...

    @method.get()
    async def list(self) -> list[Siren]:
        """List every siren of the console's Protect.

        Each has its state, volume, LED and whether it's sounding.
        """
        ...

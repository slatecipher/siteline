"""Speakers: their settings, and test sounds."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method
from clientx.tools import ToolOptions

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_GIVEN, SEND_SET
from siteline.protect.models import Speaker, SpeakerPatch

# A sound is heard by everyone nearby: destructive, and again on a second
# call.
_SOUNDS = ToolOptions(read_only=False, destructive=True, idempotent=False)
type _SpeakerVolume = Annotated[int | None, Json(ge=0, le=100)]


class Speakers(Resource, prefix="/speakers", tags=["speakers"]):
    """Speakers: their settings, and test sounds."""

    @method.get("/{speaker_id}")
    def get(self, speaker_id: str) -> Speaker:
        """Fetch one speaker.

        It has its state, volume and microphone, and whether it's playing
        something now. Use it to check one whose ID you have; `speakers_list`
        returns the same for every speaker.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
        """
        ...

    @method.patch("/{speaker_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, speaker_id: str, changes: Annotated[SpeakerPatch, Json()]) -> Speaker:
        """Change some of the speaker's settings, and keep the rest.

        Only the settings given change. It returns the speaker as it is now.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{speaker_id}/test-sound", tool_options=_SOUNDS, dump_options=SEND_GIVEN)
    def test_sound(self, speaker_id: str, volume: _SpeakerVolume = None) -> None:
        """Play the speaker's test sound, to check it works.

        People nearby hear it.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
            volume: The volume, 0 to 100; the speaker's own if left out.
        """
        ...

    @method.post("/{speaker_id}/stop-siren", tool_options=CHANGES)
    def stop_siren(self, speaker_id: str) -> None:
        """Silence the siren a speaker is sounding.

        Protect answers 400 if it isn't sounding one.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
        """
        ...

    @method.get()
    def list(self) -> list[Speaker]:
        """List every speaker of the console's Protect.

        Each has its state, volume and microphone.
        """
        ...


class AsyncSpeakers(AsyncResource, prefix="/speakers", tags=["speakers"]):
    """Speakers: their settings, and test sounds."""

    @method.get("/{speaker_id}")
    async def get(self, speaker_id: str) -> Speaker:
        """Fetch one speaker.

        It has its state, volume and microphone, and whether it's playing
        something now. Use it to check one whose ID you have; `speakers_list`
        returns the same for every speaker.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
        """
        ...

    @method.patch("/{speaker_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, speaker_id: str, changes: Annotated[SpeakerPatch, Json()]) -> Speaker:
        """Change some of the speaker's settings, and keep the rest.

        Only the settings given change. It returns the speaker as it is now.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{speaker_id}/test-sound", tool_options=_SOUNDS, dump_options=SEND_GIVEN)
    async def test_sound(self, speaker_id: str, volume: _SpeakerVolume = None) -> None:
        """Play the speaker's test sound, to check it works.

        People nearby hear it.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
            volume: The volume, 0 to 100; the speaker's own if left out.
        """
        ...

    @method.post("/{speaker_id}/stop-siren", tool_options=CHANGES)
    async def stop_siren(self, speaker_id: str) -> None:
        """Silence the siren a speaker is sounding.

        Protect answers 400 if it isn't sounding one.

        Args:
            speaker_id: The speaker's ID, from the speaker list.
        """
        ...

    @method.get()
    async def list(self) -> list[Speaker]:
        """List every speaker of the console's Protect.

        Each has its state, volume and microphone.
        """
        ...

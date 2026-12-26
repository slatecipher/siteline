"""Cameras: settings, streams, snapshots, talkback and PTZ."""

from typing import Annotated, Literal

from clientx import AsyncResource, Json, Query, Resource, Send, Url, method
from clientx.tools import ToolOptions

from siteline._constants import ADDS, CHANGES
from siteline.protect._resources._common import SEND_GIVEN, SEND_SET
from siteline.protect.models import Camera, CameraPatch, CreatedRtspsStreams, ExistingRtspsStreams, TalkbackSession

type _Quality = Literal["high", "medium", "low", "package"]
type _Qualities = Annotated[list[_Quality], Json(min_length=1), Send(embed=True)]
type _QualitiesQuery = Annotated[list[_Quality], Query(min_length=1)]
type _Channel = Annotated[Literal["main", "package"] | None, Query()]
type _HighQuality = Annotated[bool | None, Query(alias="highQuality")]
type _Patrol = Annotated[int, Url(ge=0, le=4)]
type _Preset = Annotated[int, Url(ge=-1)]

# Starting a patrol twice starts it over.
_MOVES = ToolOptions(read_only=False, destructive=True, idempotent=False)


class Ptz(Resource, prefix="/cameras/{camera_id}/ptz", tags=["cameras"]):
    """A PTZ camera's patrols and presets."""

    @method.post("/patrol/start/{slot}", tool_options=_MOVES)
    def start_patrol(self, camera_id: str, slot: _Patrol) -> None:
        """Start one of a PTZ camera's patrols, moving it through its presets.

        The camera stops watching what it watches now. Starting a patrol
        again starts it over.

        Args:
            camera_id: The PTZ camera's ID, from the camera list.
            slot: The patrol's slot, 0 to 4.
        """
        ...

    @method.post("/patrol/stop", tool_options=CHANGES)
    def stop_patrol(self, camera_id: str) -> None:
        """Stop a PTZ camera's patrol, leaving it where it is.

        It may be left facing away from what it should watch: turn it with
        `cameras_ptz_go_to_preset`, or start a patrol again with
        `cameras_ptz_start_patrol`.

        Args:
            camera_id: The PTZ camera's ID, from the camera list.
        """
        ...

    @method.post("/goto/{slot}", tool_options=CHANGES)
    def go_to_preset(self, camera_id: str, slot: _Preset) -> None:
        """Turn a PTZ camera to one of its presets.

        The camera stops watching what it watches now.

        Args:
            camera_id: The PTZ camera's ID, from the camera list.
            slot: The preset's slot: -1 for home, 0 or more for the others.
        """
        ...


class Cameras(Resource, prefix="/cameras", tags=["cameras"]):
    """Cameras: settings, streams, snapshots, talkback and PTZ."""

    ptz = Ptz()

    @method.get("/{camera_id}")
    def get(self, camera_id: str) -> Camera:
        """Fetch one camera.

        It has its state, model, video and HDR modes, microphone, LED, OSD
        and smart detection settings, and its features, such as PTZ or a
        package camera.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.patch("/{camera_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, camera_id: str, changes: Annotated[CameraPatch, Json()]) -> Camera:
        """Change some of a camera's settings, and keep the rest.

        Only the settings given change. It returns the camera as it is now.
        Turning off smart detections or recording settings can mean events
        are missed.

        Args:
            camera_id: The camera's ID, from the camera list.
            changes: The settings to change, such as `name` or `micVolume`.
        """
        ...

    @method.get("/{camera_id}/snapshot", include_in_tools=False)
    def snapshot(self, camera_id: str, channel: _Channel = None, high_quality: _HighQuality = None) -> bytes:
        """Fetch a JPEG of what a camera sees now.

        Protect answers 503 if the camera is offline.

        Args:
            camera_id: The camera's ID, from the camera list.
            channel: `package` for a camera's package camera
                (`hasPackageCamera`); `main` if left out.
            high_quality: `True` for 1080p or more, at some cost in time.
        """
        ...

    @method.get("/{camera_id}/rtsps-stream")
    def rtsps_streams(self, camera_id: str) -> ExistingRtspsStreams:
        """Show which of a camera's RTSPS streams are on, by quality.

        The stream URLs come back masked: each lets anyone who has it watch
        the camera.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.post("/{camera_id}/rtsps-stream", tool_options=ADDS, dump_options=SEND_GIVEN)
    def create_rtsps_streams(self, camera_id: str, qualities: _Qualities) -> CreatedRtspsStreams:
        """Turn on a camera's RTSPS streams, for other software to record.

        The URLs come back masked; in Python, read one with
        `.get_secret_value()`. Anyone with a URL can watch the camera.

        Args:
            camera_id: The camera's ID, from the camera list.
            qualities: The streams to turn on: `high`, `medium`, `low`, and
                `package` for a camera with a package camera.
        """
        ...

    @method.delete("/{camera_id}/rtsps-stream", tool_options=CHANGES)
    def remove_rtsps_streams(self, camera_id: str, qualities: _QualitiesQuery) -> None:
        """Turn off a camera's RTSPS streams.

        Software that records or shows them loses the picture.

        Args:
            camera_id: The camera's ID, from the camera list.
            qualities: The streams to turn off: `high`, `medium`, `low` or
                `package`.
        """
        ...

    @method.post("/{camera_id}/talkback-session", tool_options=ADDS)
    def start_talkback(self, camera_id: str) -> TalkbackSession:
        """Open a talkback session, to speak through a camera's speaker.

        It returns the RTP URL to send audio to, and the codec, sampling rate
        and bits per sample to send it in. The URL comes back masked; in
        Python, read it with `.get_secret_value()`. Protect answers 409 while
        another session is open on the camera.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.post("/{camera_id}/disable-mic-permanently", tool_options=CHANGES)
    def disable_mic_permanently(self, camera_id: str) -> Camera:
        """Turn a camera's microphone off for good.

        It can't be turned on again but by resetting the camera to factory
        defaults, which loses its settings. To mute it for now, set
        `micVolume` to 0 with `edit` instead.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.get()
    def list(self) -> list[Camera]:
        """List every camera, with its state, model, settings and features."""
        ...


class AsyncPtz(AsyncResource, prefix="/cameras/{camera_id}/ptz", tags=["cameras"]):
    """A PTZ camera's patrols and presets."""

    @method.post("/patrol/start/{slot}", tool_options=_MOVES)
    async def start_patrol(self, camera_id: str, slot: _Patrol) -> None:
        """Start one of a PTZ camera's patrols, moving it through its presets.

        The camera stops watching what it watches now. Starting a patrol
        again starts it over.

        Args:
            camera_id: The PTZ camera's ID, from the camera list.
            slot: The patrol's slot, 0 to 4.
        """
        ...

    @method.post("/patrol/stop", tool_options=CHANGES)
    async def stop_patrol(self, camera_id: str) -> None:
        """Stop a PTZ camera's patrol, leaving it where it is.

        It may be left facing away from what it should watch: turn it with
        `cameras_ptz_go_to_preset`, or start a patrol again with
        `cameras_ptz_start_patrol`.

        Args:
            camera_id: The PTZ camera's ID, from the camera list.
        """
        ...

    @method.post("/goto/{slot}", tool_options=CHANGES)
    async def go_to_preset(self, camera_id: str, slot: _Preset) -> None:
        """Turn a PTZ camera to one of its presets.

        The camera stops watching what it watches now.

        Args:
            camera_id: The PTZ camera's ID, from the camera list.
            slot: The preset's slot: -1 for home, 0 or more for the others.
        """
        ...


class AsyncCameras(AsyncResource, prefix="/cameras", tags=["cameras"]):
    """Cameras: settings, streams, snapshots, talkback and PTZ."""

    ptz = AsyncPtz()

    @method.get("/{camera_id}")
    async def get(self, camera_id: str) -> Camera:
        """Fetch one camera.

        It has its state, model, video and HDR modes, microphone, LED, OSD
        and smart detection settings, and its features, such as PTZ or a
        package camera.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.patch("/{camera_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, camera_id: str, changes: Annotated[CameraPatch, Json()]) -> Camera:
        """Change some of a camera's settings, and keep the rest.

        Only the settings given change. It returns the camera as it is now.
        Turning off smart detections or recording settings can mean events
        are missed.

        Args:
            camera_id: The camera's ID, from the camera list.
            changes: The settings to change, such as `name` or `micVolume`.
        """
        ...

    @method.get("/{camera_id}/snapshot", include_in_tools=False)
    async def snapshot(self, camera_id: str, channel: _Channel = None, high_quality: _HighQuality = None) -> bytes:
        """Fetch a JPEG of what a camera sees now.

        Protect answers 503 if the camera is offline.

        Args:
            camera_id: The camera's ID, from the camera list.
            channel: `package` for a camera's package camera
                (`hasPackageCamera`); `main` if left out.
            high_quality: `True` for 1080p or more, at some cost in time.
        """
        ...

    @method.get("/{camera_id}/rtsps-stream")
    async def rtsps_streams(self, camera_id: str) -> ExistingRtspsStreams:
        """Show which of a camera's RTSPS streams are on, by quality.

        The stream URLs come back masked: each lets anyone who has it watch
        the camera.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.post("/{camera_id}/rtsps-stream", tool_options=ADDS, dump_options=SEND_GIVEN)
    async def create_rtsps_streams(self, camera_id: str, qualities: _Qualities) -> CreatedRtspsStreams:
        """Turn on a camera's RTSPS streams, for other software to record.

        The URLs come back masked; in Python, read one with
        `.get_secret_value()`. Anyone with a URL can watch the camera.

        Args:
            camera_id: The camera's ID, from the camera list.
            qualities: The streams to turn on: `high`, `medium`, `low`, and
                `package` for a camera with a package camera.
        """
        ...

    @method.delete("/{camera_id}/rtsps-stream", tool_options=CHANGES)
    async def remove_rtsps_streams(self, camera_id: str, qualities: _QualitiesQuery) -> None:
        """Turn off a camera's RTSPS streams.

        Software that records or shows them loses the picture.

        Args:
            camera_id: The camera's ID, from the camera list.
            qualities: The streams to turn off: `high`, `medium`, `low` or
                `package`.
        """
        ...

    @method.post("/{camera_id}/talkback-session", tool_options=ADDS)
    async def start_talkback(self, camera_id: str) -> TalkbackSession:
        """Open a talkback session, to speak through a camera's speaker.

        It returns the RTP URL to send audio to, and the codec, sampling rate
        and bits per sample to send it in. The URL comes back masked; in
        Python, read it with `.get_secret_value()`. Protect answers 409 while
        another session is open on the camera.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.post("/{camera_id}/disable-mic-permanently", tool_options=CHANGES)
    async def disable_mic_permanently(self, camera_id: str) -> Camera:
        """Turn a camera's microphone off for good.

        It can't be turned on again but by resetting the camera to factory
        defaults, which loses its settings. To mute it for now, set
        `micVolume` to 0 with `edit` instead.

        Args:
            camera_id: The camera's ID, from the camera list.
        """
        ...

    @method.get()
    async def list(self) -> list[Camera]:
        """List every camera, with its state, model, settings and features."""
        ...

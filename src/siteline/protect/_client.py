"""The UniFi Protect clients."""

from typing import TYPE_CHECKING

from clientx import AsyncClientX, ClientX
from clientx.lazy import lazy_resource
from httpx2 import AsyncBaseTransport, BaseTransport

from siteline._console import ConsoleApp
from siteline._constants import USER_AGENT
from siteline.protect.models._errors import ERROR_MODEL

# Each resource is imported the first time it's used, so `import siteline`
# doesn't set up all of their endpoints: see `lazy_resource`.
if TYPE_CHECKING:
    from siteline.protect._resources.alarm_hubs import AlarmHubs, AsyncAlarmHubs
    from siteline.protect._resources.arm_profiles import AlarmManager, ArmProfiles, AsyncAlarmManager, AsyncArmProfiles
    from siteline.protect._resources.bridges import AsyncBridges, Bridges
    from siteline.protect._resources.cameras import AsyncCameras, Cameras
    from siteline.protect._resources.chimes import AsyncChimes, Chimes
    from siteline.protect._resources.files import AsyncFiles, Files
    from siteline.protect._resources.fobs import AsyncFobs, Fobs
    from siteline.protect._resources.info import AsyncInfo, Info
    from siteline.protect._resources.lights import AsyncLights, Lights
    from siteline.protect._resources.link_stations import AsyncLinkStations, LinkStations
    from siteline.protect._resources.live_views import AsyncLiveViews, LiveViews
    from siteline.protect._resources.nvrs import AsyncNvrs, Nvrs
    from siteline.protect._resources.pos import AsyncPointOfSale, PointOfSale
    from siteline.protect._resources.relays import AsyncRelays, Relays
    from siteline.protect._resources.sensors import AsyncSensors, Sensors
    from siteline.protect._resources.sirens import AsyncSirens, Sirens
    from siteline.protect._resources.speakers import AsyncSpeakers, Speakers
    from siteline.protect._resources.subscriptions import AsyncSubscriptions, Subscriptions
    from siteline.protect._resources.users import AsyncIdentityUsers, AsyncUsers, IdentityUsers, Users
    from siteline.protect._resources.viewers import AsyncViewers, Viewers


class _BaseUniFiProtect[TransportT: BaseTransport | AsyncBaseTransport](ConsoleApp[TransportT]):
    _app = "protect"


class UniFiProtect(_BaseUniFiProtect[BaseTransport], ClientX, user_agent=USER_AGENT, error_model=ERROR_MODEL):
    """A client for the UniFi Protect API of one console.

    A 4xx or 5xx response raises `clientx.StatusError`, whose `body` is a
    `ProtectError`, `ConnectorError` or `ConsoleError`, or `None` for the
    answers Protect sends without one: see `siteline.protect.protect_error`.
    """

    info: "Info" = lazy_resource("siteline.protect._resources.info:Info")
    nvr: "Nvrs" = lazy_resource("siteline.protect._resources.nvrs:Nvrs")
    cameras: "Cameras" = lazy_resource("siteline.protect._resources.cameras:Cameras")
    lights: "Lights" = lazy_resource("siteline.protect._resources.lights:Lights")
    sensors: "Sensors" = lazy_resource("siteline.protect._resources.sensors:Sensors")
    sirens: "Sirens" = lazy_resource("siteline.protect._resources.sirens:Sirens")
    speakers: "Speakers" = lazy_resource("siteline.protect._resources.speakers:Speakers")
    relays: "Relays" = lazy_resource("siteline.protect._resources.relays:Relays")
    alarm_hubs: "AlarmHubs" = lazy_resource("siteline.protect._resources.alarm_hubs:AlarmHubs")
    fobs: "Fobs" = lazy_resource("siteline.protect._resources.fobs:Fobs")
    bridges: "Bridges" = lazy_resource("siteline.protect._resources.bridges:Bridges")
    link_stations: "LinkStations" = lazy_resource("siteline.protect._resources.link_stations:LinkStations")
    chimes: "Chimes" = lazy_resource("siteline.protect._resources.chimes:Chimes")
    viewers: "Viewers" = lazy_resource("siteline.protect._resources.viewers:Viewers")
    live_views: "LiveViews" = lazy_resource("siteline.protect._resources.live_views:LiveViews")
    arm_profiles: "ArmProfiles" = lazy_resource("siteline.protect._resources.arm_profiles:ArmProfiles")
    alarm_manager: "AlarmManager" = lazy_resource("siteline.protect._resources.arm_profiles:AlarmManager")
    files: "Files" = lazy_resource("siteline.protect._resources.files:Files")
    users: "Users" = lazy_resource("siteline.protect._resources.users:Users")
    identity_users: "IdentityUsers" = lazy_resource("siteline.protect._resources.users:IdentityUsers")
    pos: "PointOfSale" = lazy_resource("siteline.protect._resources.pos:PointOfSale")
    subscriptions: "Subscriptions" = lazy_resource("siteline.protect._resources.subscriptions:Subscriptions")


class AsyncUniFiProtect(
    _BaseUniFiProtect[AsyncBaseTransport],
    AsyncClientX,
    user_agent=USER_AGENT,
    error_model=ERROR_MODEL,
):
    """The async version of `UniFiProtect`."""

    info: "AsyncInfo" = lazy_resource("siteline.protect._resources.info:AsyncInfo")
    nvr: "AsyncNvrs" = lazy_resource("siteline.protect._resources.nvrs:AsyncNvrs")
    cameras: "AsyncCameras" = lazy_resource("siteline.protect._resources.cameras:AsyncCameras")
    lights: "AsyncLights" = lazy_resource("siteline.protect._resources.lights:AsyncLights")
    sensors: "AsyncSensors" = lazy_resource("siteline.protect._resources.sensors:AsyncSensors")
    sirens: "AsyncSirens" = lazy_resource("siteline.protect._resources.sirens:AsyncSirens")
    speakers: "AsyncSpeakers" = lazy_resource("siteline.protect._resources.speakers:AsyncSpeakers")
    relays: "AsyncRelays" = lazy_resource("siteline.protect._resources.relays:AsyncRelays")
    alarm_hubs: "AsyncAlarmHubs" = lazy_resource("siteline.protect._resources.alarm_hubs:AsyncAlarmHubs")
    fobs: "AsyncFobs" = lazy_resource("siteline.protect._resources.fobs:AsyncFobs")
    bridges: "AsyncBridges" = lazy_resource("siteline.protect._resources.bridges:AsyncBridges")
    link_stations: "AsyncLinkStations" = lazy_resource("siteline.protect._resources.link_stations:AsyncLinkStations")
    chimes: "AsyncChimes" = lazy_resource("siteline.protect._resources.chimes:AsyncChimes")
    viewers: "AsyncViewers" = lazy_resource("siteline.protect._resources.viewers:AsyncViewers")
    live_views: "AsyncLiveViews" = lazy_resource("siteline.protect._resources.live_views:AsyncLiveViews")
    arm_profiles: "AsyncArmProfiles" = lazy_resource("siteline.protect._resources.arm_profiles:AsyncArmProfiles")
    alarm_manager: "AsyncAlarmManager" = lazy_resource("siteline.protect._resources.arm_profiles:AsyncAlarmManager")
    files: "AsyncFiles" = lazy_resource("siteline.protect._resources.files:AsyncFiles")
    users: "AsyncUsers" = lazy_resource("siteline.protect._resources.users:AsyncUsers")
    identity_users: "AsyncIdentityUsers" = lazy_resource("siteline.protect._resources.users:AsyncIdentityUsers")
    pos: "AsyncPointOfSale" = lazy_resource("siteline.protect._resources.pos:AsyncPointOfSale")
    subscriptions: "AsyncSubscriptions" = lazy_resource("siteline.protect._resources.subscriptions:AsyncSubscriptions")

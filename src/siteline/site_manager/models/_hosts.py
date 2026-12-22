"""The consoles linked to an account, and the apps they run."""

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel, Redacted
from siteline.site_manager.models._common import RedactedText, Text, Time


class HostApp(ApiModel):
    """An app on a console, installed or not, such as Network or Protect."""

    name: Annotated[
        str, Field(description="The app: `network`, `protect`, `access`, `talk`, `connect`, `innerspace`...")
    ]
    version: Annotated[Text, Field(description="Its version, such as `11.1.61`; none when it isn't installed.")] = None
    is_installed: Annotated[bool, Field(alias="isInstalled")] = False
    is_running: Annotated[bool, Field(alias="isRunning")] = False
    state: Annotated[Text, Field(description="`active` or `inactive`.")] = None
    status: Annotated[Text, Field(description="`ok`, or `offline` when it isn't running.")] = None
    update_available: Annotated[Text, Field(alias="updateAvailable", description="The version it can update to.")] = (
        None
    )


class HostHardware(ApiModel):
    """The console's hardware."""

    name: Annotated[Text, Field(description="Its product name, such as `UniFi Dream Machine SE`.")] = None
    shortname: Annotated[Text, Field(description="Its model code, such as `UDMPROSE`.")] = None
    firmware_version: Annotated[Text, Field(alias="firmwareVersion")] = None
    serial_number: Annotated[
        RedactedText, Field(alias="serialno", description="Its serial number, hidden: `**********` to a model.")
    ] = None


class HostLocation(ApiModel):
    """Where the console is, as set in UniFi OS.

    Each value is hidden: a model sees `**********`, and Python reads it with
    `.get_secret_value()`.
    """

    latitude: Annotated[Redacted[float] | None, Field(alias="lat")] = None
    longitude: Annotated[Redacted[float] | None, Field(alias="long")] = None
    text: Annotated[RedactedText, Field(description="The location in words, as UniFi OS shows it.")] = None


class HostUser(ApiModel):
    """The API key's account, as this console knows it.

    Each value is hidden: a model sees `**********`, and Python reads it with
    `.get_secret_value()`.
    """

    full_name: Annotated[RedactedText, Field(alias="fullName")] = None
    email: RedactedText = None
    permissions: Annotated[
        Redacted[dict[str, list[str]]] | None,
        Field(description="Its roles in each app, by permission, such as `network.management`."),
    ] = None


class HostState(ApiModel):
    """What the console last reported about itself."""

    name: Annotated[Text, Field(description="The console's name, as the UniFi interface shows it.")] = None
    hostname: Text = None
    version: Annotated[Text, Field(description="Its UniFi OS version, such as `4.1.13`.")] = None
    state: Annotated[Text, Field(description="Its connection to the cloud, such as `connected`.")] = None
    release_channel: Annotated[
        Text, Field(alias="releaseChannel", description="`release`, or an early-access channel.")
    ] = None
    timezone: Text = None
    location: HostLocation | None = None
    hardware: HostHardware | None = None
    apps: Annotated[
        list[HostApp],
        Field(alias="controllers", description="Every UniFi OS app, installed or not: check before using one."),
    ] = []


class Host(ApiModel):
    """A console, or a UniFi Network Server, linked to the account."""

    id: Annotated[str, Field(description="The host's ID: its hardware ID, a colon and a number.")]
    hardware_id: Annotated[Text, Field(alias="hardwareId")] = None
    type: Annotated[str, Field(description="`console`, or `network-server` for a self-hosted UniFi Network.")]
    ip_address: Annotated[
        Text, Field(alias="ipAddress", description="Its address on the internet, as the cloud sees it.")
    ] = None
    owner: Annotated[bool, Field(description="Whether the key's account owns it.")]
    user_data: Annotated[
        HostUser | None, Field(alias="userData", description="The key's account on it; none for a network server.")
    ] = None
    is_blocked: Annotated[bool, Field(alias="isBlocked")] = False
    registration_time: Annotated[Time, Field(alias="registrationTime", description="When it was linked, in UTC.")] = (
        None
    )
    last_connection_state_change: Annotated[
        Time, Field(alias="lastConnectionStateChange", description="When it last connected or disconnected, in UTC.")
    ] = None
    latest_backup_time: Annotated[
        Time, Field(alias="latestBackupTime", description="Its last cloud backup, in UTC.")
    ] = None
    reported_state: Annotated[
        HostState | None, Field(alias="reportedState", description="What it last reported; none while it never has.")
    ] = None

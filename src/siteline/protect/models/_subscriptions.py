# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `subscriptions` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.protect.models._bridges import Bridge
from siteline.protect.models._cameras import (
    Camera,
    CameraFeatureFlags,
    LcdMessageUnion,
    LedSettings,
    OsdSettings,
    SmartDetectSettings,
)
from siteline.protect.models._chimes import Chime, RingSettings
from siteline.protect.models._common import (
    AlarmHubStatus,
    LinkStation,
    LinkStationLedSettings,
    LinkStationThreadState,
    WirelessConnectionState,
)
from siteline.protect.models._fobs import Fob, FobArmControlSettings, FobFeatureFlags, FobKeypadSettings
from siteline.protect.models._lights import Light, LightDeviceSettings, LightModeSettings
from siteline.protect.models._nvrs import DoorbellSettings, Nvr, NvrArmMode, NvrFeatureFlags
from siteline.protect.models._relays import Relay, RelayInput, RelayLedSettings, RelayOutput
from siteline.protect.models._sensors import (
    AlarmSettings,
    BatteryStatus,
    GlassBreakSettings,
    HumiditySettings,
    LeakSettings,
    LightSettings,
    MotionSettings,
    Sensor,
    SensorFeatureFlags,
    SensorStats,
    TemperatureSettings,
)
from siteline.protect.models._sirens import Siren, SirenLedSettingsExternal, SirenStatus
from siteline.protect.models._speakers import Speaker, SpeakerFeatureFlags, SpeakerState
from siteline.protect.models._viewers import Viewer

__all__ = [
    "AiPort",
    "AiPortPartialWithReference",
    "AiPortReference",
    "AiProcessor",
    "AiProcessorPartialWithReference",
    "AiProcessorReference",
    "AlarmHubBatteryConnectedEvent",
    "AlarmHubBatteryLowEvent",
    "AlarmHubButtonPressEvent",
    "AlarmHubButtonPressEventMetadata",
    "AlarmHubButtonPressEventMetadataAlarmType",
    "AlarmHubButtonPressEventMetadataButton",
    "AlarmHubButtonPressEventMetadataDeviceId",
    "AlarmHubButtonPressEventMetadataDeviceName",
    "AlarmHubButtonPressEventMetadataPin",
    "AlarmHubButtonPressEventMetadataStatus",
    "AlarmHubDeviceTamperEvent",
    "AlarmHubDeviceTamperEventMetadata",
    "AlarmHubDeviceTamperEventMetadataDeviceName",
    "AlarmHubDeviceTamperEventMetadataStatus",
    "AlarmHubEntryClosedEvent",
    "AlarmHubEntryClosedEventMetadata",
    "AlarmHubEntryOpenedEvent",
    "AlarmHubGlassBreakEvent",
    "AlarmHubGlassBreakEventMetadata",
    "AlarmHubMotionEvent",
    "AlarmHubRelaySwitchedEvent",
    "AlarmHubSmokeEvent",
    "AlarmHubTamperEvent",
    "BridgePartialWithReference",
    "BridgeReference",
    "CameraDigitalInputChangedEvent",
    "CameraDigitalInputChangedEventMetadata",
    "CameraDigitalInputChangedEventMetadataInputChannel",
    "CameraDigitalInputChangedEventMetadataInputState",
    "CameraDigitalInputChangedEventMetadataInputToken",
    "CameraMotionEvent",
    "CameraPartialWithReference",
    "CameraReference",
    "CameraSmartDetectAudioEvent",
    "CameraSmartDetectLineEvent",
    "CameraSmartDetectLoiterEvent",
    "CameraSmartDetectZoneEvent",
    "ChimePartialWithReference",
    "ChimeReference",
    "Device",
    "DeviceAdd",
    "DeviceBulk",
    "DeviceBulkAiport",
    "DeviceBulkAiprocessor",
    "DeviceBulkBridge",
    "DeviceBulkCamera",
    "DeviceBulkChime",
    "DeviceBulkFob",
    "DeviceBulkLight",
    "DeviceBulkLinkstation",
    "DeviceBulkNvr",
    "DeviceBulkPartialWithReference",
    "DeviceBulkPartialWithReferenceAiport",
    "DeviceBulkPartialWithReferenceAiprocessor",
    "DeviceBulkPartialWithReferenceBridge",
    "DeviceBulkPartialWithReferenceCamera",
    "DeviceBulkPartialWithReferenceChime",
    "DeviceBulkPartialWithReferenceFob",
    "DeviceBulkPartialWithReferenceLight",
    "DeviceBulkPartialWithReferenceLinkstation",
    "DeviceBulkPartialWithReferenceNvr",
    "DeviceBulkPartialWithReferenceRelay",
    "DeviceBulkPartialWithReferenceSensor",
    "DeviceBulkPartialWithReferenceSiren",
    "DeviceBulkPartialWithReferenceSpeaker",
    "DeviceBulkPartialWithReferenceViewer",
    "DeviceBulkReference",
    "DeviceBulkReferenceAiport",
    "DeviceBulkReferenceAiprocessor",
    "DeviceBulkReferenceBridge",
    "DeviceBulkReferenceCamera",
    "DeviceBulkReferenceChime",
    "DeviceBulkReferenceFob",
    "DeviceBulkReferenceLight",
    "DeviceBulkReferenceLinkstation",
    "DeviceBulkReferenceNvr",
    "DeviceBulkReferenceRelay",
    "DeviceBulkReferenceSensor",
    "DeviceBulkReferenceSiren",
    "DeviceBulkReferenceSpeaker",
    "DeviceBulkReferenceViewer",
    "DeviceBulkRelay",
    "DeviceBulkSensor",
    "DeviceBulkSiren",
    "DeviceBulkSpeaker",
    "DeviceBulkViewer",
    "DeviceChange",
    "DeviceEvent",
    "DevicePartialWithReference",
    "DeviceReference",
    "DeviceRemove",
    "DeviceUpdate",
    "DevicesAdd",
    "DevicesBulkRemove",
    "DevicesBulkUpdate",
    "DevicesChange",
    "Event",
    "EventAdd",
    "EventChange",
    "EventUpdate",
    "ExternalArmProfileChange",
    "FingerprintIdentifiedEvent",
    "FingerprintMetadata",
    "FingerprintMetadataFingerprint",
    "FobPartialWithReference",
    "FobReference",
    "IntegrationExternalArmProfile",
    "IntegrationExternalArmProfileAdd",
    "IntegrationExternalArmProfilePartialWithReference",
    "IntegrationExternalArmProfileReference",
    "IntegrationExternalArmProfileRemove",
    "IntegrationExternalArmProfileSchedule",
    "IntegrationExternalArmProfileUpdate",
    "IntegrationExternalProfileAllDay",
    "IntegrationExternalProfileDay",
    "IntegrationExternalProfileInterval",
    "IntegrationExternalProfileIntervals",
    "IntegrationExternalProfileSchedule",
    "IntegrationExternalProfileTime",
    "LightMotionEvent",
    "LightPartialWithReference",
    "LightReference",
    "LinkStationPartialWithReference",
    "LinkStationReference",
    "ModelUpdateEvent",
    "NfcCardScannedEvent",
    "NfcMetadata",
    "NvrPartialWithReference",
    "NvrReference",
    "OtherDevice",
    "OtherDeviceBulk",
    "OtherDeviceBulkPartialWithReference",
    "OtherDeviceBulkReference",
    "OtherDeviceChange",
    "OtherDevicePartialWithReference",
    "OtherDeviceReference",
    "OtherDevicesChange",
    "OtherEvent",
    "OtherEventChange",
    "OtherExternalArmProfileChange",
    "OtherIntegrationExternalProfileDay",
    "RelayInputChangedEvent",
    "RelayInputChangedEventMetadata",
    "RelayPartialWithReference",
    "RelayReference",
    "RingEvent",
    "SensorAlarmEvent",
    "SensorAlarmEventMetadata",
    "SensorBatteryLowEvent",
    "SensorBatteryLowEventMetadata",
    "SensorBatteryLowEventMetadataSensorBatteryPercentage",
    "SensorButtonPressedEvent",
    "SensorButtonPressedEventMetadata",
    "SensorClosedEvent",
    "SensorClosedEventMetadata",
    "SensorClosedEventMetadataSensorMountType",
    "SensorCoFaultEvent",
    "SensorExtremeValueEvent",
    "SensorExtremeValueEventMetadata",
    "SensorExtremeValueEventMetadataSensorType",
    "SensorExtremeValueEventMetadataSensorValue",
    "SensorExtremeValueEventMetadataStatus",
    "SensorMotionEvent",
    "SensorOpenEvent",
    "SensorPartialWithReference",
    "SensorReference",
    "SensorSmokeBatteryLowEvent",
    "SensorSmokeEndOfLifeEvent",
    "SensorSmokeFaultEvent",
    "SensorSmokeNeedsCleaningEvent",
    "SensorSmokeTestEvent",
    "SensorSmokeTestEventMetadata",
    "SensorTamperEvent",
    "SensorVapeEvent",
    "SensorWaterLeakEvent",
    "SirenPartialWithReference",
    "SirenReference",
    "SpeakerPartialWithReference",
    "SpeakerReference",
    "ViewerPartialWithReference",
    "ViewerReference",
]


class AiPort(ApiModel):
    """Ai port"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["aiport"], Field(alias="modelKey", description="The model key of the aiport")] = (
        "aiport"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of device")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class AiPortPartialWithReference(ApiModel):
    """Ai port partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["aiport"], Field(alias="modelKey", description="The model key of the aiport")] = (
        "aiport"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of device")]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class AiPortReference(ApiModel):
    """Ai port reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["aiport"], Field(alias="modelKey", description="The model key of the aiport")] = (
        "aiport"
    )
    id: Annotated[str, Field(description="The primary key of device")]


class AiProcessor(ApiModel):
    """Ai processor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["aiprocessor"], Field(alias="modelKey", description="The model key of the aiprocessor")
    ] = "aiprocessor"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: Annotated[str, Field(description="The primary key of device")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class AiProcessorPartialWithReference(ApiModel):
    """Ai processor partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["aiprocessor"], Field(alias="modelKey", description="The model key of the aiprocessor")
    ] = "aiprocessor"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of device")]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class AiProcessorReference(ApiModel):
    """Ai processor reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["aiprocessor"], Field(alias="modelKey", description="The model key of the aiprocessor")
    ] = "aiprocessor"
    id: Annotated[str, Field(description="The primary key of device")]


class AlarmHubBatteryConnectedEvent(ApiModel):
    """Alarm hub battery has been connected"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubBatteryConnected"] = "alarmHubBatteryConnected"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubBatteryLowEvent(ApiModel):
    """Alarm hub battery level is low"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubBatteryLow"] = "alarmHubBatteryLow"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubButtonPressEvent(ApiModel):
    """Alarm hub emergency button has been pressed"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubButtonPress"] = "alarmHubButtonPress"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubButtonPressEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubButtonPressEventMetadata(ApiModel):
    """Alarm hub button press event metadata"""

    alarm_type: Annotated[
        AlarmHubButtonPressEventMetadataAlarmType, Field(alias="alarmType", description="A type of sensor alarm")
    ]
    button: Annotated[AlarmHubButtonPressEventMetadataButton, Field(description="The button that was pressed")]
    device_id: Annotated[
        AlarmHubButtonPressEventMetadataDeviceId, Field(alias="deviceId", description="The device ID of the alarm hub")
    ]
    device_name: Annotated[
        AlarmHubButtonPressEventMetadataDeviceName,
        Field(alias="deviceName", description="The configured name of the input"),
    ]
    pin: Annotated[AlarmHubButtonPressEventMetadataPin, Field(description="The alarm hub input pin channel")]
    status: Annotated[AlarmHubButtonPressEventMetadataStatus, Field(description="The status of the alarm hub input")]


class AlarmHubButtonPressEventMetadataAlarmType(ApiModel):
    """A type of sensor alarm"""

    text: Literal["smoke", "CO", "glassBreak", "sensorButtonPress", "tamper", "short", "cut"] | str


class AlarmHubButtonPressEventMetadataButton(ApiModel):
    """The button that was pressed"""

    text: (
        Literal[
            "function", "alarmHubButton", "arm", "disarm", "night", "panic", "left", "right", "input1", "input2", "main"
        ]
        | str
    )


class AlarmHubButtonPressEventMetadataDeviceId(ApiModel):
    """The device ID of the alarm hub"""

    text: str


class AlarmHubButtonPressEventMetadataDeviceName(ApiModel):
    """The configured name of the input"""

    text: str


class AlarmHubButtonPressEventMetadataPin(ApiModel):
    """The alarm hub input pin channel"""

    text: str


class AlarmHubButtonPressEventMetadataStatus(ApiModel):
    """The status of the alarm hub input"""

    text: str


class AlarmHubDeviceTamperEvent(ApiModel):
    """Alarm hub device tamper status has changed"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubDeviceTamper"] = "alarmHubDeviceTamper"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubDeviceTamperEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubDeviceTamperEventMetadata(ApiModel):
    """Alarm hub device tamper event metadata"""

    device_id: Annotated[
        AlarmHubButtonPressEventMetadataDeviceId, Field(alias="deviceId", description="The device ID of the alarm hub")
    ]
    device_name: Annotated[
        AlarmHubDeviceTamperEventMetadataDeviceName | None,
        Field(alias="deviceName", description="The configured name of the alarm hub"),
    ] = None
    status: Annotated[
        AlarmHubDeviceTamperEventMetadataStatus, Field(description="The physical tamper state of the alarm hub")
    ]
    user_name: Annotated[str | None, Field(alias="userName")] = None


class AlarmHubDeviceTamperEventMetadataDeviceName(ApiModel):
    """The configured name of the alarm hub"""

    text: str


class AlarmHubDeviceTamperEventMetadataStatus(ApiModel):
    """The physical tamper state of the alarm hub"""

    text: Literal["tampered", "restored"] | str


class AlarmHubEntryClosedEvent(ApiModel):
    """Alarm hub entry sensor has closed"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubEntryClosed"] = "alarmHubEntryClosed"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubEntryClosedEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubEntryClosedEventMetadata(ApiModel):
    """Alarm hub entry closed event metadata"""

    device_id: Annotated[
        AlarmHubButtonPressEventMetadataDeviceId, Field(alias="deviceId", description="The device ID of the alarm hub")
    ]
    device_name: Annotated[
        AlarmHubButtonPressEventMetadataDeviceName,
        Field(alias="deviceName", description="The configured name of the input"),
    ]
    pin: Annotated[AlarmHubButtonPressEventMetadataPin, Field(description="The alarm hub input pin channel")]
    status: Annotated[AlarmHubButtonPressEventMetadataStatus, Field(description="The status of the alarm hub input")]


class AlarmHubEntryOpenedEvent(ApiModel):
    """Alarm hub entry sensor has opened"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubEntryOpened"] = "alarmHubEntryOpened"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubEntryClosedEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubGlassBreakEvent(ApiModel):
    """Alarm hub glass break detector has been triggered"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubGlassBreak"] = "alarmHubGlassBreak"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubGlassBreakEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubGlassBreakEventMetadata(ApiModel):
    """Alarm hub glass break event metadata"""

    alarm_type: Annotated[
        AlarmHubButtonPressEventMetadataAlarmType, Field(alias="alarmType", description="A type of sensor alarm")
    ]
    device_id: Annotated[
        AlarmHubButtonPressEventMetadataDeviceId, Field(alias="deviceId", description="The device ID of the alarm hub")
    ]
    device_name: Annotated[
        AlarmHubButtonPressEventMetadataDeviceName,
        Field(alias="deviceName", description="The configured name of the input"),
    ]
    pin: Annotated[AlarmHubButtonPressEventMetadataPin, Field(description="The alarm hub input pin channel")]
    status: Annotated[AlarmHubButtonPressEventMetadataStatus, Field(description="The status of the alarm hub input")]


class AlarmHubMotionEvent(ApiModel):
    """Alarm hub motion input has been triggered"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubMotion"] = "alarmHubMotion"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubEntryClosedEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubRelaySwitchedEvent(ApiModel):
    """Alarm hub relay output has been switched"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubRelaySwitched"] = "alarmHubRelaySwitched"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubSmokeEvent(ApiModel):
    """Alarm hub smoke detector has been triggered"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubSmoke"] = "alarmHubSmoke"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubGlassBreakEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class AlarmHubTamperEvent(ApiModel):
    """Alarm hub input has been tampered with"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["alarmHubTamper"] = "alarmHubTamper"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: AlarmHubGlassBreakEventMetadata | None = None
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class BridgePartialWithReference(ApiModel):
    """Bridge partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["bridge"], Field(alias="modelKey", description="The model key of the bridge")] = (
        "bridge"
    )
    clients: Annotated[list[str] | None, Field(description="Array of IoT devices mac that bridge is reserving for")] = (
        None
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of bridge")]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    max_clients: Annotated[
        float | None,
        Field(
            alias="maxClients",
            description="The max acceptable client number of a V2 bridge. V1 bridge does not support this feature.",
        ),
    ] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    platform: Annotated[str | None, Field(description="The bridge platform")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class BridgeReference(ApiModel):
    """Bridge reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["bridge"], Field(alias="modelKey", description="The model key of the bridge")] = (
        "bridge"
    )
    id: Annotated[str, Field(description="The primary key of bridge")]


class CameraDigitalInputChangedEvent(ApiModel):
    """An ONVIF camera digital input has changed state (circuit opened or closed)"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["cameraDigitalInputChanged"] = "cameraDigitalInputChanged"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: CameraDigitalInputChangedEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class CameraDigitalInputChangedEventMetadata(ApiModel):
    """Camera digital input changed event metadata"""

    input_channel: Annotated[
        CameraDigitalInputChangedEventMetadataInputChannel | None,
        Field(alias="inputChannel", description="The channel index of the relay input"),
    ] = None
    input_state: Annotated[
        CameraDigitalInputChangedEventMetadataInputState,
        Field(alias="inputState", description="The state of the relay input circuit"),
    ]
    input_token: Annotated[
        CameraDigitalInputChangedEventMetadataInputToken | None,
        Field(alias="inputToken", description="The ONVIF token of the camera digital input"),
    ] = None


class CameraDigitalInputChangedEventMetadataInputChannel(ApiModel):
    """The channel index of the relay input"""

    text: str


class CameraDigitalInputChangedEventMetadataInputState(ApiModel):
    """The state of the relay input circuit"""

    text: Literal["circuitClosed", "circuitOpen"] | str


class CameraDigitalInputChangedEventMetadataInputToken(ApiModel):
    """The ONVIF token of the camera digital input"""

    text: str


class CameraMotionEvent(ApiModel):
    """Camera has started or finished detecting motion"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["motion"] = "motion"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class CameraPartialWithReference(ApiModel):
    """Camera partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["camera"], Field(alias="modelKey", description="The model key of the camera")] = (
        "camera"
    )
    active_patrol_slot: Annotated[
        float | None,
        Field(
            alias="activePatrolSlot",
            description="The slot number (0-4) of the patrol that is currently running, or null if no patrol is running",
        ),
    ] = None
    feature_flags: Annotated[CameraFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    has_package_camera: Annotated[
        bool | None, Field(alias="hasPackageCamera", description="Whether the camera has a package camera.")
    ] = None
    hdr_type: Annotated[
        Literal["auto", "on", "off"] | str | None,
        Field(alias="hdrType", description="High Dynamic Range (HDR) mode setting."),
    ] = None
    id: Annotated[str, Field(description="The primary key of camera")]
    is_mic_enabled: Annotated[
        bool | None, Field(alias="isMicEnabled", description="Whether or not the microphone on camera is enabled")
    ] = None
    lcd_message: Annotated[LcdMessageUnion | None, Field(alias="lcdMessage")] = None
    led_settings: Annotated[LedSettings | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    mic_volume: Annotated[float | None, Field(alias="micVolume", description="Mic volume: a number from 0-100.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    osd_settings: Annotated[OsdSettings | None, Field(alias="osdSettings")] = None
    smart_detect_settings: Annotated[SmartDetectSettings | None, Field(alias="smartDetectSettings")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    video_mode: Annotated[
        Literal["default", "highFps", "sport", "slowShutter", "lprReflex", "lprNoneReflex", "antiFlicker"] | str | None,
        Field(alias="videoMode", description="Current video mode of the camera"),
    ] = None


class CameraReference(ApiModel):
    """Camera reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["camera"], Field(alias="modelKey", description="The model key of the camera")] = (
        "camera"
    )
    id: Annotated[str, Field(description="The primary key of camera")]


class CameraSmartDetectAudioEvent(ApiModel):
    """Camera has started or finished a smart audio-based detection"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["smartAudioDetect"] = "smartAudioDetect"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    smart_detect_types: Annotated[
        list[
            Literal[
                "alrmSmoke",
                "alrmCmonx",
                "alrmSiren",
                "alrmBabyCry",
                "alrmSpeak",
                "alrmBark",
                "alrmBurglar",
                "alrmCarHorn",
                "alrmGlassBreak",
            ]
            | str
        ]
        | None,
        Field(alias="smartDetectTypes"),
    ]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class CameraSmartDetectLineEvent(ApiModel):
    """Camera has started or finished a smart video-based line detection"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["smartDetectLine"] = "smartDetectLine"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    smart_detect_types: Annotated[
        list[Literal["person", "vehicle", "package", "licensePlate", "face", "animal"] | str] | None,
        Field(alias="smartDetectTypes"),
    ]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class CameraSmartDetectLoiterEvent(ApiModel):
    """Camera has started or finished a smart video-based loiter detection"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["smartDetectLoiterZone"] = "smartDetectLoiterZone"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    smart_detect_types: Annotated[
        list[Literal["person", "vehicle", "package", "licensePlate", "face", "animal"] | str] | None,
        Field(alias="smartDetectTypes"),
    ]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class CameraSmartDetectZoneEvent(ApiModel):
    """Camera has started or finished a smart video-based zone detection"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["smartDetectZone"] = "smartDetectZone"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    smart_detect_types: Annotated[
        list[Literal["person", "vehicle", "package", "licensePlate", "face", "animal"] | str] | None,
        Field(alias="smartDetectTypes"),
    ]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class ChimePartialWithReference(ApiModel):
    """Chime partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["chime"], Field(alias="modelKey", description="The model key of the chime")] = "chime"
    camera_ids: Annotated[
        list[str] | None,
        Field(alias="cameraIds", description="The list of (doorbell-only) cameras which this chime is paired to."),
    ] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of chime")]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    ring_settings: Annotated[
        list[RingSettings] | None,
        Field(
            alias="ringSettings",
            description="List of custom ringtone settings for (doorbell-only) cameras paired to this chime.",
        ),
    ] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class ChimeReference(ApiModel):
    """Chime reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["chime"], Field(alias="modelKey", description="The model key of the chime")] = "chime"
    id: Annotated[str, Field(description="The primary key of chime")]


type Device = Annotated[
    Annotated[Nvr, Tag("Nvr")]
    | Annotated[Camera, Tag("Camera")]
    | Annotated[Chime, Tag("Chime")]
    | Annotated[Light, Tag("Light")]
    | Annotated[Viewer, Tag("Viewer")]
    | Annotated[Speaker, Tag("Speaker")]
    | Annotated[Bridge, Tag("Bridge")]
    | Annotated[Sensor, Tag("Sensor")]
    | Annotated[Siren, Tag("Siren")]
    | Annotated[Fob, Tag("Fob")]
    | Annotated[Relay, Tag("Relay")]
    | Annotated[AiProcessor, Tag("AiProcessor")]
    | Annotated[AiPort, Tag("AiPort")]
    | Annotated[LinkStation, Tag("LinkStation")]
    | Annotated[OtherDevice, Tag("OtherDevice")],
    Discriminator(
        tag_of(
            "modelKey",
            "model_key",
            {
                "nvr": "Nvr",
                "camera": "Camera",
                "chime": "Chime",
                "light": "Light",
                "viewer": "Viewer",
                "speaker": "Speaker",
                "bridge": "Bridge",
                "sensor": "Sensor",
                "siren": "Siren",
                "fob": "Fob",
                "relay": "Relay",
                "aiprocessor": "AiProcessor",
                "aiport": "AiPort",
                "linkstation": "LinkStation",
            },
            "OtherDevice",
        )
    ),
]
"""Device: one of its variants, by `model_key`; `OtherDevice` for one siteline doesn't know."""


class DeviceAdd(ApiModel):
    """Device add"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["add"] = "add"
    item: Device


type DeviceBulk = Annotated[
    Annotated[DeviceBulkNvr, Tag("DeviceBulkNvr")]
    | Annotated[DeviceBulkCamera, Tag("DeviceBulkCamera")]
    | Annotated[DeviceBulkChime, Tag("DeviceBulkChime")]
    | Annotated[DeviceBulkLight, Tag("DeviceBulkLight")]
    | Annotated[DeviceBulkViewer, Tag("DeviceBulkViewer")]
    | Annotated[DeviceBulkSpeaker, Tag("DeviceBulkSpeaker")]
    | Annotated[DeviceBulkBridge, Tag("DeviceBulkBridge")]
    | Annotated[DeviceBulkSensor, Tag("DeviceBulkSensor")]
    | Annotated[DeviceBulkSiren, Tag("DeviceBulkSiren")]
    | Annotated[DeviceBulkFob, Tag("DeviceBulkFob")]
    | Annotated[DeviceBulkRelay, Tag("DeviceBulkRelay")]
    | Annotated[DeviceBulkAiprocessor, Tag("DeviceBulkAiprocessor")]
    | Annotated[DeviceBulkAiport, Tag("DeviceBulkAiport")]
    | Annotated[DeviceBulkLinkstation, Tag("DeviceBulkLinkstation")]
    | Annotated[OtherDeviceBulk, Tag("OtherDeviceBulk")],
    Discriminator(
        tag_of(
            "modelKey",
            "model_key",
            {
                "nvr": "DeviceBulkNvr",
                "camera": "DeviceBulkCamera",
                "chime": "DeviceBulkChime",
                "light": "DeviceBulkLight",
                "viewer": "DeviceBulkViewer",
                "speaker": "DeviceBulkSpeaker",
                "bridge": "DeviceBulkBridge",
                "sensor": "DeviceBulkSensor",
                "siren": "DeviceBulkSiren",
                "fob": "DeviceBulkFob",
                "relay": "DeviceBulkRelay",
                "aiprocessor": "DeviceBulkAiprocessor",
                "aiport": "DeviceBulkAiport",
                "linkstation": "DeviceBulkLinkstation",
            },
            "OtherDeviceBulk",
        )
    ),
]
"""Device bulk: one of its variants, by `model_key`; `OtherDeviceBulk` for one siteline doesn't know."""


class DeviceBulkAiport(ApiModel):
    """Device bulk aiport"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["aiport"], Field(alias="modelKey", description="The model key of the aiport")] = (
        "aiport"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class DeviceBulkAiprocessor(ApiModel):
    """Device bulk aiprocessor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["aiprocessor"], Field(alias="modelKey", description="The model key of the aiprocessor")
    ] = "aiprocessor"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class DeviceBulkBridge(ApiModel):
    """Device bulk bridge"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["bridge"], Field(alias="modelKey", description="The model key of the bridge")] = (
        "bridge"
    )
    clients: Annotated[list[str], Field(description="Array of IoT devices mac that bridge is reserving for")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    max_clients: Annotated[
        float,
        Field(
            alias="maxClients",
            description="The max acceptable client number of a V2 bridge. V1 bridge does not support this feature.",
        ),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")]
    platform: Annotated[str | None, Field(description="The bridge platform")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class DeviceBulkCamera(ApiModel):
    """Device bulk camera"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["camera"], Field(alias="modelKey", description="The model key of the camera")] = (
        "camera"
    )
    active_patrol_slot: Annotated[
        float | None,
        Field(
            alias="activePatrolSlot",
            description="The slot number (0-4) of the patrol that is currently running, or null if no patrol is running",
        ),
    ]
    feature_flags: Annotated[CameraFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    has_package_camera: Annotated[
        bool, Field(alias="hasPackageCamera", description="Whether the camera has a package camera.")
    ]
    hdr_type: Annotated[
        Literal["auto", "on", "off"] | str, Field(alias="hdrType", description="High Dynamic Range (HDR) mode setting.")
    ]
    id: str | list[str]
    is_mic_enabled: Annotated[
        bool, Field(alias="isMicEnabled", description="Whether or not the microphone on camera is enabled")
    ]
    lcd_message: Annotated[LcdMessageUnion, Field(alias="lcdMessage")]
    led_settings: Annotated[LedSettings, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    mic_volume: Annotated[float, Field(alias="micVolume", description="Mic volume: a number from 0-100.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    osd_settings: Annotated[OsdSettings, Field(alias="osdSettings")]
    smart_detect_settings: Annotated[SmartDetectSettings, Field(alias="smartDetectSettings")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    video_mode: Annotated[
        Literal["default", "highFps", "sport", "slowShutter", "lprReflex", "lprNoneReflex", "antiFlicker"] | str,
        Field(alias="videoMode", description="Current video mode of the camera"),
    ]


class DeviceBulkChime(ApiModel):
    """Device bulk chime"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["chime"], Field(alias="modelKey", description="The model key of the chime")] = "chime"
    camera_ids: Annotated[
        list[str],
        Field(alias="cameraIds", description="The list of (doorbell-only) cameras which this chime is paired to."),
    ]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    ring_settings: Annotated[
        list[RingSettings],
        Field(
            alias="ringSettings",
            description="List of custom ringtone settings for (doorbell-only) cameras paired to this chime.",
        ),
    ]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class DeviceBulkFob(ApiModel):
    """Device bulk fob"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["fob"], Field(alias="modelKey", description="The model key of the fob")] = "fob"
    arm_control_settings: Annotated[FobArmControlSettings, Field(alias="armControlSettings")]
    away_state: Annotated[
        Literal["ONLINE", "RECENTLY_SEEN", "NO_RECENT_HEARTBEAT", "DEVICE_LOST"] | str,
        Field(alias="awayState", description="Fob presence/away state."),
    ]
    button_labels: Annotated[
        Literal["securityActions", "positionHint"] | str,
        Field(
            alias="buttonLabels", description="Label style applied when this fob is rendered in button selection lists."
        ),
    ]
    feature_flags: Annotated[FobFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    keypad_settings: Annotated[FobKeypadSettings, Field(alias="keypadSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class DeviceBulkLight(ApiModel):
    """Device bulk light"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["light"], Field(alias="modelKey", description="The model key of the light")] = "light"
    camera: Annotated[str | None, Field(description="Which camera is configured to be paired to this light.")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    is_dark: Annotated[
        bool, Field(alias="isDark", description="Whether the light is currently sensing that it's in a dark scene.")
    ]
    is_light_force_enabled: Annotated[
        bool,
        Field(alias="isLightForceEnabled", description="Whether the light has its main LED currently force-enabled."),
    ]
    is_light_on: Annotated[
        bool, Field(alias="isLightOn", description="Whether the light has its main LED currently enabled.")
    ]
    is_pir_motion_detected: Annotated[
        bool, Field(alias="isPirMotionDetected", description="Whether the light PIR is currently detecting motion")
    ]
    last_motion: Annotated[
        float | None,
        Field(
            alias="lastMotion", description="Unix timestamp of the last time the PIR motion-detection was triggered."
        ),
    ]
    light_device_settings: Annotated[LightDeviceSettings, Field(alias="lightDeviceSettings")]
    light_mode_settings: Annotated[LightModeSettings, Field(alias="lightModeSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


class DeviceBulkLinkstation(ApiModel):
    """Device bulk linkstation"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["linkstation"], Field(alias="modelKey", description="The model key of the linkstation")
    ] = "linkstation"
    alarm_hub: Annotated[AlarmHubStatus | None, Field(alias="alarmHub")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    is_alarm_hub: Annotated[bool, Field(alias="isAlarmHub", description="Whether the linkstation is an alarm hub.")]
    last_event: Annotated[
        float | None, Field(alias="lastEvent", description="Timestamp when any last event was detected.")
    ]
    led_settings: Annotated[LinkStationLedSettings, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    thread_state: Annotated[LinkStationThreadState, Field(alias="threadState")]
    type: Annotated[str | None, Field(description="The device model name.")]


class DeviceBulkNvr(ApiModel):
    """Device bulk NVR"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["nvr"], Field(alias="modelKey", description="The model key of the nvr")] = "nvr"
    arm_mode: Annotated[NvrArmMode, Field(alias="armMode")]
    doorbell_settings: Annotated[DoorbellSettings, Field(alias="doorbellSettings")]
    feature_flags: Annotated[NvrFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="GUID of the NVR")]
    id: str | list[str]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    type: Annotated[str, Field(description="The NVR model name.")]


type DeviceBulkPartialWithReference = Annotated[
    Annotated[DeviceBulkPartialWithReferenceNvr, Tag("DeviceBulkPartialWithReferenceNvr")]
    | Annotated[DeviceBulkPartialWithReferenceCamera, Tag("DeviceBulkPartialWithReferenceCamera")]
    | Annotated[DeviceBulkPartialWithReferenceChime, Tag("DeviceBulkPartialWithReferenceChime")]
    | Annotated[DeviceBulkPartialWithReferenceLight, Tag("DeviceBulkPartialWithReferenceLight")]
    | Annotated[DeviceBulkPartialWithReferenceViewer, Tag("DeviceBulkPartialWithReferenceViewer")]
    | Annotated[DeviceBulkPartialWithReferenceSpeaker, Tag("DeviceBulkPartialWithReferenceSpeaker")]
    | Annotated[DeviceBulkPartialWithReferenceBridge, Tag("DeviceBulkPartialWithReferenceBridge")]
    | Annotated[DeviceBulkPartialWithReferenceSensor, Tag("DeviceBulkPartialWithReferenceSensor")]
    | Annotated[DeviceBulkPartialWithReferenceSiren, Tag("DeviceBulkPartialWithReferenceSiren")]
    | Annotated[DeviceBulkPartialWithReferenceFob, Tag("DeviceBulkPartialWithReferenceFob")]
    | Annotated[DeviceBulkPartialWithReferenceRelay, Tag("DeviceBulkPartialWithReferenceRelay")]
    | Annotated[DeviceBulkPartialWithReferenceAiprocessor, Tag("DeviceBulkPartialWithReferenceAiprocessor")]
    | Annotated[DeviceBulkPartialWithReferenceAiport, Tag("DeviceBulkPartialWithReferenceAiport")]
    | Annotated[DeviceBulkPartialWithReferenceLinkstation, Tag("DeviceBulkPartialWithReferenceLinkstation")]
    | Annotated[OtherDeviceBulkPartialWithReference, Tag("OtherDeviceBulkPartialWithReference")],
    Discriminator(
        tag_of(
            "modelKey",
            "model_key",
            {
                "nvr": "DeviceBulkPartialWithReferenceNvr",
                "camera": "DeviceBulkPartialWithReferenceCamera",
                "chime": "DeviceBulkPartialWithReferenceChime",
                "light": "DeviceBulkPartialWithReferenceLight",
                "viewer": "DeviceBulkPartialWithReferenceViewer",
                "speaker": "DeviceBulkPartialWithReferenceSpeaker",
                "bridge": "DeviceBulkPartialWithReferenceBridge",
                "sensor": "DeviceBulkPartialWithReferenceSensor",
                "siren": "DeviceBulkPartialWithReferenceSiren",
                "fob": "DeviceBulkPartialWithReferenceFob",
                "relay": "DeviceBulkPartialWithReferenceRelay",
                "aiprocessor": "DeviceBulkPartialWithReferenceAiprocessor",
                "aiport": "DeviceBulkPartialWithReferenceAiport",
                "linkstation": "DeviceBulkPartialWithReferenceLinkstation",
            },
            "OtherDeviceBulkPartialWithReference",
        )
    ),
]
"""Device bulk partial with reference: one of its variants, by `model_key`; `OtherDeviceBulkPartialWithReference` for one siteline doesn't know."""


class DeviceBulkPartialWithReferenceAiport(ApiModel):
    """Device bulk partial with reference aiport"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["aiport"], Field(alias="modelKey", description="The model key of the aiport")] = (
        "aiport"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class DeviceBulkPartialWithReferenceAiprocessor(ApiModel):
    """Device bulk partial with reference aiprocessor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["aiprocessor"], Field(alias="modelKey", description="The model key of the aiprocessor")
    ] = "aiprocessor"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class DeviceBulkPartialWithReferenceBridge(ApiModel):
    """Device bulk partial with reference bridge"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["bridge"], Field(alias="modelKey", description="The model key of the bridge")] = (
        "bridge"
    )
    clients: Annotated[list[str] | None, Field(description="Array of IoT devices mac that bridge is reserving for")] = (
        None
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    max_clients: Annotated[
        float | None,
        Field(
            alias="maxClients",
            description="The max acceptable client number of a V2 bridge. V1 bridge does not support this feature.",
        ),
    ] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    platform: Annotated[str | None, Field(description="The bridge platform")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class DeviceBulkPartialWithReferenceCamera(ApiModel):
    """Device bulk partial with reference camera"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["camera"], Field(alias="modelKey", description="The model key of the camera")] = (
        "camera"
    )
    active_patrol_slot: Annotated[
        float | None,
        Field(
            alias="activePatrolSlot",
            description="The slot number (0-4) of the patrol that is currently running, or null if no patrol is running",
        ),
    ] = None
    feature_flags: Annotated[CameraFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    has_package_camera: Annotated[
        bool | None, Field(alias="hasPackageCamera", description="Whether the camera has a package camera.")
    ] = None
    hdr_type: Annotated[
        Literal["auto", "on", "off"] | str | None,
        Field(alias="hdrType", description="High Dynamic Range (HDR) mode setting."),
    ] = None
    id: str | list[str]
    is_mic_enabled: Annotated[
        bool | None, Field(alias="isMicEnabled", description="Whether or not the microphone on camera is enabled")
    ] = None
    lcd_message: Annotated[LcdMessageUnion | None, Field(alias="lcdMessage")] = None
    led_settings: Annotated[LedSettings | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    mic_volume: Annotated[float | None, Field(alias="micVolume", description="Mic volume: a number from 0-100.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    osd_settings: Annotated[OsdSettings | None, Field(alias="osdSettings")] = None
    smart_detect_settings: Annotated[SmartDetectSettings | None, Field(alias="smartDetectSettings")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    video_mode: Annotated[
        Literal["default", "highFps", "sport", "slowShutter", "lprReflex", "lprNoneReflex", "antiFlicker"] | str | None,
        Field(alias="videoMode", description="Current video mode of the camera"),
    ] = None


class DeviceBulkPartialWithReferenceChime(ApiModel):
    """Device bulk partial with reference chime"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["chime"], Field(alias="modelKey", description="The model key of the chime")] = "chime"
    camera_ids: Annotated[
        list[str] | None,
        Field(alias="cameraIds", description="The list of (doorbell-only) cameras which this chime is paired to."),
    ] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    ring_settings: Annotated[
        list[RingSettings] | None,
        Field(
            alias="ringSettings",
            description="List of custom ringtone settings for (doorbell-only) cameras paired to this chime.",
        ),
    ] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class DeviceBulkPartialWithReferenceFob(ApiModel):
    """Device bulk partial with reference fob"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["fob"], Field(alias="modelKey", description="The model key of the fob")] = "fob"
    arm_control_settings: Annotated[FobArmControlSettings | None, Field(alias="armControlSettings")] = None
    away_state: Annotated[
        Literal["ONLINE", "RECENTLY_SEEN", "NO_RECENT_HEARTBEAT", "DEVICE_LOST"] | str | None,
        Field(alias="awayState", description="Fob presence/away state."),
    ] = None
    button_labels: Annotated[
        Literal["securityActions", "positionHint"] | str | None,
        Field(
            alias="buttonLabels", description="Label style applied when this fob is rendered in button selection lists."
        ),
    ] = None
    feature_flags: Annotated[FobFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    keypad_settings: Annotated[FobKeypadSettings | None, Field(alias="keypadSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class DeviceBulkPartialWithReferenceLight(ApiModel):
    """Device bulk partial with reference light"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["light"], Field(alias="modelKey", description="The model key of the light")] = "light"
    camera: Annotated[str | None, Field(description="Which camera is configured to be paired to this light.")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    is_dark: Annotated[
        bool | None,
        Field(alias="isDark", description="Whether the light is currently sensing that it's in a dark scene."),
    ] = None
    is_light_force_enabled: Annotated[
        bool | None,
        Field(alias="isLightForceEnabled", description="Whether the light has its main LED currently force-enabled."),
    ] = None
    is_light_on: Annotated[
        bool | None, Field(alias="isLightOn", description="Whether the light has its main LED currently enabled.")
    ] = None
    is_pir_motion_detected: Annotated[
        bool | None,
        Field(alias="isPirMotionDetected", description="Whether the light PIR is currently detecting motion"),
    ] = None
    last_motion: Annotated[
        float | None,
        Field(
            alias="lastMotion", description="Unix timestamp of the last time the PIR motion-detection was triggered."
        ),
    ] = None
    light_device_settings: Annotated[LightDeviceSettings | None, Field(alias="lightDeviceSettings")] = None
    light_mode_settings: Annotated[LightModeSettings | None, Field(alias="lightModeSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class DeviceBulkPartialWithReferenceLinkstation(ApiModel):
    """Device bulk partial with reference linkstation"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["linkstation"], Field(alias="modelKey", description="The model key of the linkstation")
    ] = "linkstation"
    alarm_hub: Annotated[AlarmHubStatus | None, Field(alias="alarmHub")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    is_alarm_hub: Annotated[
        bool | None, Field(alias="isAlarmHub", description="Whether the linkstation is an alarm hub.")
    ] = None
    last_event: Annotated[
        float | None, Field(alias="lastEvent", description="Timestamp when any last event was detected.")
    ] = None
    led_settings: Annotated[LinkStationLedSettings | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    thread_state: Annotated[LinkStationThreadState | None, Field(alias="threadState")] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class DeviceBulkPartialWithReferenceNvr(ApiModel):
    """Device bulk partial with reference NVR"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["nvr"], Field(alias="modelKey", description="The model key of the nvr")] = "nvr"
    arm_mode: Annotated[NvrArmMode | None, Field(alias="armMode")] = None
    doorbell_settings: Annotated[DoorbellSettings | None, Field(alias="doorbellSettings")] = None
    feature_flags: Annotated[NvrFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="GUID of the NVR")] = None
    id: str | list[str]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    type: Annotated[str | None, Field(description="The NVR model name.")] = None


class DeviceBulkPartialWithReferenceRelay(ApiModel):
    """Device bulk partial with reference relay"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["relay"], Field(alias="modelKey", description="The model key of the relay")] = "relay"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    inputs: list[RelayInput] | None = None
    led_settings: Annotated[RelayLedSettings | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    outputs: list[RelayOutput] | None = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class DeviceBulkPartialWithReferenceSensor(ApiModel):
    """Device bulk partial with reference sensor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["sensor"], Field(alias="modelKey", description="The model key of the sensor")] = (
        "sensor"
    )
    alarm_settings: Annotated[AlarmSettings | None, Field(alias="alarmSettings")] = None
    alarm_triggered_at: Annotated[
        float | None,
        Field(
            alias="alarmTriggeredAt",
            description="Unix timestamp when the smoke or carbon monoxide alarm was triggered, nullable.",
        ),
    ] = None
    arm_profile_ids: Annotated[
        list[str] | None,
        Field(
            alias="armProfileIds",
            description="When `scheduleMode` is `when_armed`, restricts armed-mode detection to these arm profile ids. Empty or null = all profiles.",
        ),
    ] = None
    battery_status: Annotated[BatteryStatus | None, Field(alias="batteryStatus")] = None
    external_leak_detected_at: Annotated[
        float | None,
        Field(
            alias="externalLeakDetectedAt",
            description="Unix timestamp when the sensor detected an external water leak, nullable.",
        ),
    ] = None
    feature_flags: Annotated[SensorFeatureFlags | None, Field(alias="featureFlags")] = None
    glass_break_settings: Annotated[GlassBreakSettings | None, Field(alias="glassBreakSettings")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    has_custom_sensitivity_when_armed: Annotated[
        bool | None,
        Field(
            alias="hasCustomSensitivityWhenArmed",
            description="When true, glass break and motion both use their respective `sensitivityWhenArmed` value while the system is armed.",
        ),
    ] = None
    humidity_settings: Annotated[HumiditySettings | None, Field(alias="humiditySettings")] = None
    id: str | list[str]
    is_motion_detected: Annotated[
        bool | None, Field(alias="isMotionDetected", description="Whether sensor is currently detecting the motion.")
    ] = None
    is_mounted_incorrectly: Annotated[
        bool | None,
        Field(
            alias="isMountedIncorrectly",
            description="Whether the sensor reports an incorrect mounting orientation (e.g. upside down), null if the sensor doesn't support orientation reporting or hasn't reported yet.",
        ),
    ] = None
    is_opened: Annotated[
        bool | None, Field(alias="isOpened", description="Whether the door/window/garage is opened.")
    ] = None
    leak_detected_at: Annotated[
        float | None,
        Field(alias="leakDetectedAt", description="Unix timestamp when the sensor detected a water leak, nullable."),
    ] = None
    leak_settings: Annotated[LeakSettings | None, Field(alias="leakSettings")] = None
    light_settings: Annotated[LightSettings | None, Field(alias="lightSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    motion_detected_at: Annotated[
        float | None, Field(alias="motionDetectedAt", description="Unix timestamp when the last motion was detected.")
    ] = None
    motion_settings: Annotated[MotionSettings | None, Field(alias="motionSettings")] = None
    mount_type: Annotated[
        Literal["door", "window", "garage", "leak", "none"] | str | None,
        Field(alias="mountType", description="Mounting type of the sensor."),
    ] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    open_status_changed_at: Annotated[
        float | None,
        Field(
            alias="openStatusChangedAt",
            description="Unix timestamp when the door/window/garage was last opened or closed, nullable.",
        ),
    ] = None
    schedule_mode: Annotated[
        Literal["always", "when_armed"] | str | None,
        Field(
            alias="scheduleMode",
            description="When armed-mode detection runs: `always` or only `when_armed`. Applies to both glass break and motion together.",
        ),
    ] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    stats: SensorStats | None = None
    tampering_detected_at: Annotated[
        float | None,
        Field(alias="tamperingDetectedAt", description="Unix timestamp when the sensor detected tampering, nullable."),
    ] = None
    temperature_settings: Annotated[TemperatureSettings | None, Field(alias="temperatureSettings")] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class DeviceBulkPartialWithReferenceSiren(ApiModel):
    """Device bulk partial with reference siren"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["siren"], Field(alias="modelKey", description="The model key of the siren")] = "siren"
    connection_type: Annotated[
        Literal["ucp4", "lora"] | str | None,
        Field(alias="connectionType", description="The connection type of the siren."),
    ] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    led_settings: Annotated[SirenLedSettingsExternal | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    siren_status: Annotated[SirenStatus | None, Field(alias="sirenStatus")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    volume: Annotated[int | None, Field(description="Volume: a number from 1-100.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class DeviceBulkPartialWithReferenceSpeaker(ApiModel):
    """Device bulk partial with reference speaker"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["speaker"], Field(alias="modelKey", description="The model key of the speaker")] = (
        "speaker"
    )
    feature_flags: Annotated[SpeakerFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    is_mic_enabled: Annotated[
        bool | None, Field(alias="isMicEnabled", description="Whether or not the microphone on the speaker is enabled.")
    ] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    mic_volume: Annotated[int | None, Field(alias="micVolume", description="Mic volume: a number from 0-100.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    speaker_state: Annotated[SpeakerState | None, Field(alias="speakerState")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    volume: Annotated[int | None, Field(description="Speaker volume: a number from 0-100.")] = None


class DeviceBulkPartialWithReferenceViewer(ApiModel):
    """Device bulk partial with reference viewer"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["viewer"], Field(alias="modelKey", description="The model key of the viewer")] = (
        "viewer"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: str | list[str]
    liveview: Annotated[str | None, Field(description="The primary key of liveview")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    stream_limit: Annotated[
        float | None, Field(alias="streamLimit", description="Count of maximum supported parallel live streams.")
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


type DeviceBulkReference = Annotated[
    Annotated[DeviceBulkReferenceNvr, Tag("DeviceBulkReferenceNvr")]
    | Annotated[DeviceBulkReferenceCamera, Tag("DeviceBulkReferenceCamera")]
    | Annotated[DeviceBulkReferenceChime, Tag("DeviceBulkReferenceChime")]
    | Annotated[DeviceBulkReferenceLight, Tag("DeviceBulkReferenceLight")]
    | Annotated[DeviceBulkReferenceViewer, Tag("DeviceBulkReferenceViewer")]
    | Annotated[DeviceBulkReferenceSpeaker, Tag("DeviceBulkReferenceSpeaker")]
    | Annotated[DeviceBulkReferenceBridge, Tag("DeviceBulkReferenceBridge")]
    | Annotated[DeviceBulkReferenceSensor, Tag("DeviceBulkReferenceSensor")]
    | Annotated[DeviceBulkReferenceSiren, Tag("DeviceBulkReferenceSiren")]
    | Annotated[DeviceBulkReferenceFob, Tag("DeviceBulkReferenceFob")]
    | Annotated[DeviceBulkReferenceRelay, Tag("DeviceBulkReferenceRelay")]
    | Annotated[DeviceBulkReferenceAiprocessor, Tag("DeviceBulkReferenceAiprocessor")]
    | Annotated[DeviceBulkReferenceAiport, Tag("DeviceBulkReferenceAiport")]
    | Annotated[DeviceBulkReferenceLinkstation, Tag("DeviceBulkReferenceLinkstation")]
    | Annotated[OtherDeviceBulkReference, Tag("OtherDeviceBulkReference")],
    Discriminator(
        tag_of(
            "modelKey",
            "model_key",
            {
                "nvr": "DeviceBulkReferenceNvr",
                "camera": "DeviceBulkReferenceCamera",
                "chime": "DeviceBulkReferenceChime",
                "light": "DeviceBulkReferenceLight",
                "viewer": "DeviceBulkReferenceViewer",
                "speaker": "DeviceBulkReferenceSpeaker",
                "bridge": "DeviceBulkReferenceBridge",
                "sensor": "DeviceBulkReferenceSensor",
                "siren": "DeviceBulkReferenceSiren",
                "fob": "DeviceBulkReferenceFob",
                "relay": "DeviceBulkReferenceRelay",
                "aiprocessor": "DeviceBulkReferenceAiprocessor",
                "aiport": "DeviceBulkReferenceAiport",
                "linkstation": "DeviceBulkReferenceLinkstation",
            },
            "OtherDeviceBulkReference",
        )
    ),
]
"""Device bulk reference: one of its variants, by `model_key`; `OtherDeviceBulkReference` for one siteline doesn't know."""


class DeviceBulkReferenceAiport(ApiModel):
    """Device bulk reference aiport"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["aiport"], Field(alias="modelKey", description="The model key of the aiport")] = (
        "aiport"
    )
    id: str | list[str]


class DeviceBulkReferenceAiprocessor(ApiModel):
    """Device bulk reference aiprocessor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["aiprocessor"], Field(alias="modelKey", description="The model key of the aiprocessor")
    ] = "aiprocessor"
    id: str | list[str]


class DeviceBulkReferenceBridge(ApiModel):
    """Device bulk reference bridge"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["bridge"], Field(alias="modelKey", description="The model key of the bridge")] = (
        "bridge"
    )
    id: str | list[str]


class DeviceBulkReferenceCamera(ApiModel):
    """Device bulk reference camera"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["camera"], Field(alias="modelKey", description="The model key of the camera")] = (
        "camera"
    )
    id: str | list[str]


class DeviceBulkReferenceChime(ApiModel):
    """Device bulk reference chime"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["chime"], Field(alias="modelKey", description="The model key of the chime")] = "chime"
    id: str | list[str]


class DeviceBulkReferenceFob(ApiModel):
    """Device bulk reference fob"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["fob"], Field(alias="modelKey", description="The model key of the fob")] = "fob"
    id: str | list[str]


class DeviceBulkReferenceLight(ApiModel):
    """Device bulk reference light"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["light"], Field(alias="modelKey", description="The model key of the light")] = "light"
    id: str | list[str]


class DeviceBulkReferenceLinkstation(ApiModel):
    """Device bulk reference linkstation"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["linkstation"], Field(alias="modelKey", description="The model key of the linkstation")
    ] = "linkstation"
    id: str | list[str]


class DeviceBulkReferenceNvr(ApiModel):
    """Device bulk reference NVR"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["nvr"], Field(alias="modelKey", description="The model key of the nvr")] = "nvr"
    id: str | list[str]


class DeviceBulkReferenceRelay(ApiModel):
    """Device bulk reference relay"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["relay"], Field(alias="modelKey", description="The model key of the relay")] = "relay"
    id: str | list[str]


class DeviceBulkReferenceSensor(ApiModel):
    """Device bulk reference sensor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["sensor"], Field(alias="modelKey", description="The model key of the sensor")] = (
        "sensor"
    )
    id: str | list[str]


class DeviceBulkReferenceSiren(ApiModel):
    """Device bulk reference siren"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["siren"], Field(alias="modelKey", description="The model key of the siren")] = "siren"
    id: str | list[str]


class DeviceBulkReferenceSpeaker(ApiModel):
    """Device bulk reference speaker"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["speaker"], Field(alias="modelKey", description="The model key of the speaker")] = (
        "speaker"
    )
    id: str | list[str]


class DeviceBulkReferenceViewer(ApiModel):
    """Device bulk reference viewer"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["viewer"], Field(alias="modelKey", description="The model key of the viewer")] = (
        "viewer"
    )
    id: str | list[str]


class DeviceBulkRelay(ApiModel):
    """Device bulk relay"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["relay"], Field(alias="modelKey", description="The model key of the relay")] = "relay"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    inputs: list[RelayInput]
    led_settings: Annotated[RelayLedSettings, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    outputs: list[RelayOutput]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class DeviceBulkSensor(ApiModel):
    """Device bulk sensor"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["sensor"], Field(alias="modelKey", description="The model key of the sensor")] = (
        "sensor"
    )
    alarm_settings: Annotated[AlarmSettings, Field(alias="alarmSettings")]
    alarm_triggered_at: Annotated[
        float | None,
        Field(
            alias="alarmTriggeredAt",
            description="Unix timestamp when the smoke or carbon monoxide alarm was triggered, nullable.",
        ),
    ]
    arm_profile_ids: Annotated[
        list[str] | None,
        Field(
            alias="armProfileIds",
            description="When `scheduleMode` is `when_armed`, restricts armed-mode detection to these arm profile ids. Empty or null = all profiles.",
        ),
    ]
    battery_status: Annotated[BatteryStatus, Field(alias="batteryStatus")]
    external_leak_detected_at: Annotated[
        float | None,
        Field(
            alias="externalLeakDetectedAt",
            description="Unix timestamp when the sensor detected an external water leak, nullable.",
        ),
    ]
    feature_flags: Annotated[SensorFeatureFlags | None, Field(alias="featureFlags")] = None
    glass_break_settings: Annotated[GlassBreakSettings, Field(alias="glassBreakSettings")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    has_custom_sensitivity_when_armed: Annotated[
        bool,
        Field(
            alias="hasCustomSensitivityWhenArmed",
            description="When true, glass break and motion both use their respective `sensitivityWhenArmed` value while the system is armed.",
        ),
    ]
    humidity_settings: Annotated[HumiditySettings, Field(alias="humiditySettings")]
    id: str | list[str]
    is_motion_detected: Annotated[
        bool, Field(alias="isMotionDetected", description="Whether sensor is currently detecting the motion.")
    ]
    is_mounted_incorrectly: Annotated[
        bool | None,
        Field(
            alias="isMountedIncorrectly",
            description="Whether the sensor reports an incorrect mounting orientation (e.g. upside down), null if the sensor doesn't support orientation reporting or hasn't reported yet.",
        ),
    ]
    is_opened: Annotated[bool | None, Field(alias="isOpened", description="Whether the door/window/garage is opened.")]
    leak_detected_at: Annotated[
        float | None,
        Field(alias="leakDetectedAt", description="Unix timestamp when the sensor detected a water leak, nullable."),
    ]
    leak_settings: Annotated[LeakSettings, Field(alias="leakSettings")]
    light_settings: Annotated[LightSettings, Field(alias="lightSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    motion_detected_at: Annotated[
        float | None, Field(alias="motionDetectedAt", description="Unix timestamp when the last motion was detected.")
    ]
    motion_settings: Annotated[MotionSettings, Field(alias="motionSettings")]
    mount_type: Annotated[
        Literal["door", "window", "garage", "leak", "none"] | str,
        Field(alias="mountType", description="Mounting type of the sensor."),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")]
    open_status_changed_at: Annotated[
        float | None,
        Field(
            alias="openStatusChangedAt",
            description="Unix timestamp when the door/window/garage was last opened or closed, nullable.",
        ),
    ]
    schedule_mode: Annotated[
        Literal["always", "when_armed"] | str,
        Field(
            alias="scheduleMode",
            description="When armed-mode detection runs: `always` or only `when_armed`. Applies to both glass break and motion together.",
        ),
    ]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    stats: SensorStats
    tampering_detected_at: Annotated[
        float | None,
        Field(alias="tamperingDetectedAt", description="Unix timestamp when the sensor detected tampering, nullable."),
    ]
    temperature_settings: Annotated[TemperatureSettings, Field(alias="temperatureSettings")]
    type: Annotated[str | None, Field(description="The device model name.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class DeviceBulkSiren(ApiModel):
    """Device bulk siren"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["siren"], Field(alias="modelKey", description="The model key of the siren")] = "siren"
    connection_type: Annotated[
        Literal["ucp4", "lora"] | str, Field(alias="connectionType", description="The connection type of the siren.")
    ]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    led_settings: Annotated[SirenLedSettingsExternal, Field(alias="ledSettings")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    siren_status: Annotated[SirenStatus, Field(alias="sirenStatus")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    volume: Annotated[int, Field(description="Volume: a number from 1-100.")]
    wireless_connection_state: Annotated[WirelessConnectionState, Field(alias="wirelessConnectionState")]


class DeviceBulkSpeaker(ApiModel):
    """Device bulk speaker"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["speaker"], Field(alias="modelKey", description="The model key of the speaker")] = (
        "speaker"
    )
    feature_flags: Annotated[SpeakerFeatureFlags, Field(alias="featureFlags")]
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    is_mic_enabled: Annotated[
        bool, Field(alias="isMicEnabled", description="Whether or not the microphone on the speaker is enabled.")
    ]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    mic_volume: Annotated[int, Field(alias="micVolume", description="Mic volume: a number from 0-100.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    speaker_state: Annotated[SpeakerState, Field(alias="speakerState")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]
    volume: Annotated[int, Field(description="Speaker volume: a number from 0-100.")]


class DeviceBulkViewer(ApiModel):
    """Device bulk viewer"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["viewer"], Field(alias="modelKey", description="The model key of the viewer")] = (
        "viewer"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")]
    id: str | list[str]
    liveview: Annotated[str | None, Field(description="The primary key of liveview")]
    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    name: Annotated[str | None, Field(description="The name of the device.")]
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str, Field(description="Connection state of the device.")
    ]
    stream_limit: Annotated[
        float, Field(alias="streamLimit", description="Count of maximum supported parallel live streams.")
    ]
    type: Annotated[str | None, Field(description="The device model name.")]


type DeviceChange = Annotated[
    Annotated[DeviceAdd, Tag("DeviceAdd")]
    | Annotated[DeviceUpdate, Tag("DeviceUpdate")]
    | Annotated[DeviceRemove, Tag("DeviceRemove")]
    | Annotated[OtherDeviceChange, Tag("OtherDeviceChange")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"add": "DeviceAdd", "update": "DeviceUpdate", "remove": "DeviceRemove"},
            "OtherDeviceChange",
        )
    ),
]
"""A device which was created, updated or deleted: one of its variants, by `type`; `OtherDeviceChange` for one siteline doesn't know."""


type DeviceEvent = DeviceChange | DevicesChange
"""Device(s) which was created, updated or deleted: the first of these it matches."""


type DevicePartialWithReference = Annotated[
    Annotated[NvrPartialWithReference, Tag("NvrPartialWithReference")]
    | Annotated[CameraPartialWithReference, Tag("CameraPartialWithReference")]
    | Annotated[ChimePartialWithReference, Tag("ChimePartialWithReference")]
    | Annotated[LightPartialWithReference, Tag("LightPartialWithReference")]
    | Annotated[ViewerPartialWithReference, Tag("ViewerPartialWithReference")]
    | Annotated[SpeakerPartialWithReference, Tag("SpeakerPartialWithReference")]
    | Annotated[BridgePartialWithReference, Tag("BridgePartialWithReference")]
    | Annotated[SensorPartialWithReference, Tag("SensorPartialWithReference")]
    | Annotated[SirenPartialWithReference, Tag("SirenPartialWithReference")]
    | Annotated[FobPartialWithReference, Tag("FobPartialWithReference")]
    | Annotated[RelayPartialWithReference, Tag("RelayPartialWithReference")]
    | Annotated[AiProcessorPartialWithReference, Tag("AiProcessorPartialWithReference")]
    | Annotated[AiPortPartialWithReference, Tag("AiPortPartialWithReference")]
    | Annotated[LinkStationPartialWithReference, Tag("LinkStationPartialWithReference")]
    | Annotated[OtherDevicePartialWithReference, Tag("OtherDevicePartialWithReference")],
    Discriminator(
        tag_of(
            "modelKey",
            "model_key",
            {
                "nvr": "NvrPartialWithReference",
                "camera": "CameraPartialWithReference",
                "chime": "ChimePartialWithReference",
                "light": "LightPartialWithReference",
                "viewer": "ViewerPartialWithReference",
                "speaker": "SpeakerPartialWithReference",
                "bridge": "BridgePartialWithReference",
                "sensor": "SensorPartialWithReference",
                "siren": "SirenPartialWithReference",
                "fob": "FobPartialWithReference",
                "relay": "RelayPartialWithReference",
                "aiprocessor": "AiProcessorPartialWithReference",
                "aiport": "AiPortPartialWithReference",
                "linkstation": "LinkStationPartialWithReference",
            },
            "OtherDevicePartialWithReference",
        )
    ),
]
"""Device partial with reference: one of its variants, by `model_key`; `OtherDevicePartialWithReference` for one siteline doesn't know."""


type DeviceReference = Annotated[
    Annotated[NvrReference, Tag("NvrReference")]
    | Annotated[CameraReference, Tag("CameraReference")]
    | Annotated[ChimeReference, Tag("ChimeReference")]
    | Annotated[LightReference, Tag("LightReference")]
    | Annotated[ViewerReference, Tag("ViewerReference")]
    | Annotated[SpeakerReference, Tag("SpeakerReference")]
    | Annotated[BridgeReference, Tag("BridgeReference")]
    | Annotated[SensorReference, Tag("SensorReference")]
    | Annotated[SirenReference, Tag("SirenReference")]
    | Annotated[FobReference, Tag("FobReference")]
    | Annotated[RelayReference, Tag("RelayReference")]
    | Annotated[AiProcessorReference, Tag("AiProcessorReference")]
    | Annotated[AiPortReference, Tag("AiPortReference")]
    | Annotated[LinkStationReference, Tag("LinkStationReference")]
    | Annotated[OtherDeviceReference, Tag("OtherDeviceReference")],
    Discriminator(
        tag_of(
            "modelKey",
            "model_key",
            {
                "nvr": "NvrReference",
                "camera": "CameraReference",
                "chime": "ChimeReference",
                "light": "LightReference",
                "viewer": "ViewerReference",
                "speaker": "SpeakerReference",
                "bridge": "BridgeReference",
                "sensor": "SensorReference",
                "siren": "SirenReference",
                "fob": "FobReference",
                "relay": "RelayReference",
                "aiprocessor": "AiProcessorReference",
                "aiport": "AiPortReference",
                "linkstation": "LinkStationReference",
            },
            "OtherDeviceReference",
        )
    ),
]
"""Device reference: one of its variants, by `model_key`; `OtherDeviceReference` for one siteline doesn't know."""


class DeviceRemove(ApiModel):
    """Device remove"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["remove"] = "remove"
    item: DeviceReference


class DeviceUpdate(ApiModel):
    """Device update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["update"] = "update"
    item: DevicePartialWithReference


class DevicesAdd(ApiModel):
    """Devices add"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["add"] = "add"
    item: DeviceBulk


class DevicesBulkRemove(ApiModel):
    """Devices bulk remove"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["remove"] = "remove"
    item: DeviceBulkReference


class DevicesBulkUpdate(ApiModel):
    """Devices bulk update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["update"] = "update"
    item: DeviceBulkPartialWithReference


type DevicesChange = Annotated[
    Annotated[DevicesAdd, Tag("DevicesAdd")]
    | Annotated[DevicesBulkUpdate, Tag("DevicesBulkUpdate")]
    | Annotated[DevicesBulkRemove, Tag("DevicesBulkRemove")]
    | Annotated[OtherDevicesChange, Tag("OtherDevicesChange")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"add": "DevicesAdd", "update": "DevicesBulkUpdate", "remove": "DevicesBulkRemove"},
            "OtherDevicesChange",
        )
    ),
]
"""Devices which were created, updated or deleted: one of its variants, by `type`; `OtherDevicesChange` for one siteline doesn't know."""


type Event = Annotated[
    Annotated[RingEvent, Tag("RingEvent")]
    | Annotated[SensorExtremeValueEvent, Tag("SensorExtremeValueEvent")]
    | Annotated[SensorWaterLeakEvent, Tag("SensorWaterLeakEvent")]
    | Annotated[SensorTamperEvent, Tag("SensorTamperEvent")]
    | Annotated[SensorBatteryLowEvent, Tag("SensorBatteryLowEvent")]
    | Annotated[SensorAlarmEvent, Tag("SensorAlarmEvent")]
    | Annotated[SensorVapeEvent, Tag("SensorVapeEvent")]
    | Annotated[SensorOpenEvent, Tag("SensorOpenEvent")]
    | Annotated[SensorClosedEvent, Tag("SensorClosedEvent")]
    | Annotated[SensorSmokeTestEvent, Tag("SensorSmokeTestEvent")]
    | Annotated[SensorSmokeBatteryLowEvent, Tag("SensorSmokeBatteryLowEvent")]
    | Annotated[SensorSmokeNeedsCleaningEvent, Tag("SensorSmokeNeedsCleaningEvent")]
    | Annotated[SensorSmokeFaultEvent, Tag("SensorSmokeFaultEvent")]
    | Annotated[SensorCoFaultEvent, Tag("SensorCoFaultEvent")]
    | Annotated[SensorSmokeEndOfLifeEvent, Tag("SensorSmokeEndOfLifeEvent")]
    | Annotated[SensorMotionEvent, Tag("SensorMotionEvent")]
    | Annotated[SensorButtonPressedEvent, Tag("SensorButtonPressedEvent")]
    | Annotated[LightMotionEvent, Tag("LightMotionEvent")]
    | Annotated[CameraMotionEvent, Tag("CameraMotionEvent")]
    | Annotated[CameraSmartDetectAudioEvent, Tag("CameraSmartDetectAudioEvent")]
    | Annotated[CameraSmartDetectZoneEvent, Tag("CameraSmartDetectZoneEvent")]
    | Annotated[CameraSmartDetectLineEvent, Tag("CameraSmartDetectLineEvent")]
    | Annotated[CameraSmartDetectLoiterEvent, Tag("CameraSmartDetectLoiterEvent")]
    | Annotated[RelayInputChangedEvent, Tag("RelayInputChangedEvent")]
    | Annotated[CameraDigitalInputChangedEvent, Tag("CameraDigitalInputChangedEvent")]
    | Annotated[AlarmHubMotionEvent, Tag("AlarmHubMotionEvent")]
    | Annotated[AlarmHubEntryOpenedEvent, Tag("AlarmHubEntryOpenedEvent")]
    | Annotated[AlarmHubEntryClosedEvent, Tag("AlarmHubEntryClosedEvent")]
    | Annotated[AlarmHubSmokeEvent, Tag("AlarmHubSmokeEvent")]
    | Annotated[AlarmHubGlassBreakEvent, Tag("AlarmHubGlassBreakEvent")]
    | Annotated[AlarmHubButtonPressEvent, Tag("AlarmHubButtonPressEvent")]
    | Annotated[AlarmHubTamperEvent, Tag("AlarmHubTamperEvent")]
    | Annotated[AlarmHubDeviceTamperEvent, Tag("AlarmHubDeviceTamperEvent")]
    | Annotated[AlarmHubRelaySwitchedEvent, Tag("AlarmHubRelaySwitchedEvent")]
    | Annotated[AlarmHubBatteryLowEvent, Tag("AlarmHubBatteryLowEvent")]
    | Annotated[AlarmHubBatteryConnectedEvent, Tag("AlarmHubBatteryConnectedEvent")]
    | Annotated[NfcCardScannedEvent, Tag("NfcCardScannedEvent")]
    | Annotated[FingerprintIdentifiedEvent, Tag("FingerprintIdentifiedEvent")]
    | Annotated[OtherEvent, Tag("OtherEvent")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "ring": "RingEvent",
                "sensorExtremeValues": "SensorExtremeValueEvent",
                "sensorWaterLeak": "SensorWaterLeakEvent",
                "sensorTamper": "SensorTamperEvent",
                "sensorBatteryLow": "SensorBatteryLowEvent",
                "sensorAlarm": "SensorAlarmEvent",
                "sensorVape": "SensorVapeEvent",
                "sensorOpened": "SensorOpenEvent",
                "sensorClosed": "SensorClosedEvent",
                "sensorSmokeTest": "SensorSmokeTestEvent",
                "sensorSmokeBatteryLow": "SensorSmokeBatteryLowEvent",
                "sensorSmokeNeedsCleaning": "SensorSmokeNeedsCleaningEvent",
                "sensorSmokeFault": "SensorSmokeFaultEvent",
                "sensorCoFault": "SensorCoFaultEvent",
                "sensorSmokeEndOfLife": "SensorSmokeEndOfLifeEvent",
                "sensorMotion": "SensorMotionEvent",
                "sensorButtonPressed": "SensorButtonPressedEvent",
                "lightMotion": "LightMotionEvent",
                "motion": "CameraMotionEvent",
                "smartAudioDetect": "CameraSmartDetectAudioEvent",
                "smartDetectZone": "CameraSmartDetectZoneEvent",
                "smartDetectLine": "CameraSmartDetectLineEvent",
                "smartDetectLoiterZone": "CameraSmartDetectLoiterEvent",
                "relayInputChanged": "RelayInputChangedEvent",
                "cameraDigitalInputChanged": "CameraDigitalInputChangedEvent",
                "alarmHubMotion": "AlarmHubMotionEvent",
                "alarmHubEntryOpened": "AlarmHubEntryOpenedEvent",
                "alarmHubEntryClosed": "AlarmHubEntryClosedEvent",
                "alarmHubSmoke": "AlarmHubSmokeEvent",
                "alarmHubGlassBreak": "AlarmHubGlassBreakEvent",
                "alarmHubButtonPress": "AlarmHubButtonPressEvent",
                "alarmHubTamper": "AlarmHubTamperEvent",
                "alarmHubDeviceTamper": "AlarmHubDeviceTamperEvent",
                "alarmHubRelaySwitched": "AlarmHubRelaySwitchedEvent",
                "alarmHubBatteryLow": "AlarmHubBatteryLowEvent",
                "alarmHubBatteryConnected": "AlarmHubBatteryConnectedEvent",
                "nfcCardScanned": "NfcCardScannedEvent",
                "fingerprintIdentified": "FingerprintIdentifiedEvent",
            },
            "OtherEvent",
        )
    ),
]
"""Event: one of its variants, by `type`; `OtherEvent` for one siteline doesn't know."""


class EventAdd(ApiModel):
    """Event add"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["add"] = "add"
    item: Event


type EventChange = Annotated[
    Annotated[EventAdd, Tag("EventAdd")]
    | Annotated[EventUpdate, Tag("EventUpdate")]
    | Annotated[OtherEventChange, Tag("OtherEventChange")],
    Discriminator(tag_of("type", "type", {"add": "EventAdd", "update": "EventUpdate"}, "OtherEventChange")),
]
"""An event that was created or updated: one of its variants, by `type`; `OtherEventChange` for one siteline doesn't know."""


class EventUpdate(ApiModel):
    """Event update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["update"] = "update"
    item: Event


type ExternalArmProfileChange = Annotated[
    Annotated[IntegrationExternalArmProfileAdd, Tag("IntegrationExternalArmProfileAdd")]
    | Annotated[IntegrationExternalArmProfileUpdate, Tag("IntegrationExternalArmProfileUpdate")]
    | Annotated[IntegrationExternalArmProfileRemove, Tag("IntegrationExternalArmProfileRemove")]
    | Annotated[OtherExternalArmProfileChange, Tag("OtherExternalArmProfileChange")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "add": "IntegrationExternalArmProfileAdd",
                "update": "IntegrationExternalArmProfileUpdate",
                "remove": "IntegrationExternalArmProfileRemove",
            },
            "OtherExternalArmProfileChange",
        )
    ),
]
"""An external arm profile which was created, updated or removed: one of its variants, by `type`; `OtherExternalArmProfileChange` for one siteline doesn't know."""


class FingerprintIdentifiedEvent(ApiModel):
    """A fingerprint was scanned at a device"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["fingerprintIdentified"] = "fingerprintIdentified"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: FingerprintMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class FingerprintMetadata(ApiModel):
    """Fingerprint metadata"""

    fingerprint: FingerprintMetadataFingerprint


class FingerprintMetadataFingerprint(ApiModel):
    """Fingerprint metadata fingerprint"""

    ulp_id: Annotated[
        str | None,
        Field(
            alias="ulpId",
            description="The unique id of the UniFi Identity user. Matches the id field of the corresponding UlpUser. Matches the ucoreUserId field of the corresponding Protect User. Null if the credential was not recognized.",
        ),
    ]


class FobPartialWithReference(ApiModel):
    """Fob partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["fob"], Field(alias="modelKey", description="The model key of the fob")] = "fob"
    arm_control_settings: Annotated[FobArmControlSettings | None, Field(alias="armControlSettings")] = None
    away_state: Annotated[
        Literal["ONLINE", "RECENTLY_SEEN", "NO_RECENT_HEARTBEAT", "DEVICE_LOST"] | str | None,
        Field(alias="awayState", description="Fob presence/away state."),
    ] = None
    button_labels: Annotated[
        Literal["securityActions", "positionHint"] | str | None,
        Field(
            alias="buttonLabels", description="Label style applied when this fob is rendered in button selection lists."
        ),
    ] = None
    feature_flags: Annotated[FobFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of fob")]
    keypad_settings: Annotated[FobKeypadSettings | None, Field(alias="keypadSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class FobReference(ApiModel):
    """Fob reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["fob"], Field(alias="modelKey", description="The model key of the fob")] = "fob"
    id: Annotated[str, Field(description="The primary key of fob")]


class IntegrationExternalArmProfile(ApiModel):
    """Integration external arm profile"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["externalArmProfile"], Field(alias="modelKey")] = "externalArmProfile"
    activation_delay: float | None = None
    active_breach_id: float | None = None
    alarm_ids: list[str]
    arms_without_pin: bool | None = None
    created_at: str
    created_by: str | None = None
    deactivation_delay: float | None = None
    has_pin: bool | None = None
    id: str
    schedule: IntegrationExternalArmProfileSchedule | None = None
    skips_pin_lockout: bool | None = None
    state: Literal["disarmed", "arming", "armed", "breaching", "breached"] | str
    state_promotion_due_at: str | None = None
    state_set_at: str | None = None
    title: str
    updated_at: str | None = None
    updated_by: str | None = None


class IntegrationExternalArmProfileAdd(ApiModel):
    """Integration external arm profile add"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["add"] = "add"
    item: IntegrationExternalArmProfile


class IntegrationExternalArmProfilePartialWithReference(ApiModel):
    """Integration external arm profile partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["externalArmProfile"], Field(alias="modelKey")] = "externalArmProfile"
    activation_delay: float | None = None
    active_breach_id: float | None = None
    alarm_ids: list[str] | None = None
    arms_without_pin: bool | None = None
    created_at: str | None = None
    created_by: str | None = None
    deactivation_delay: float | None = None
    has_pin: bool | None = None
    id: str
    schedule: IntegrationExternalArmProfileSchedule | None = None
    skips_pin_lockout: bool | None = None
    state: Literal["disarmed", "arming", "armed", "breaching", "breached"] | str | None = None
    state_promotion_due_at: str | None = None
    state_set_at: str | None = None
    title: str | None = None
    updated_at: str | None = None
    updated_by: str | None = None


class IntegrationExternalArmProfileReference(ApiModel):
    """Integration external arm profile reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["externalArmProfile"], Field(alias="modelKey")] = "externalArmProfile"
    activation_delay: float | None = None
    active_breach_id: float | None = None
    alarm_ids: list[str]
    arms_without_pin: bool | None = None
    created_at: str
    created_by: str | None = None
    deactivation_delay: float | None = None
    has_pin: bool | None = None
    id: str
    schedule: IntegrationExternalArmProfileSchedule | None = None
    skips_pin_lockout: bool | None = None
    state: Literal["disarmed", "arming", "armed", "breaching", "breached"] | str
    state_promotion_due_at: str | None = None
    state_set_at: str | None = None
    title: str
    updated_at: str | None = None
    updated_by: str | None = None


class IntegrationExternalArmProfileRemove(ApiModel):
    """Integration external arm profile remove"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["remove"] = "remove"
    item: IntegrationExternalArmProfileReference


type IntegrationExternalArmProfileSchedule = IntegrationExternalProfileSchedule | None
"""Integration external arm profile schedule: the first of these it matches."""


class IntegrationExternalArmProfileUpdate(ApiModel):
    """Integration external arm profile update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["update"] = "update"
    item: IntegrationExternalArmProfilePartialWithReference


class IntegrationExternalProfileAllDay(ApiModel):
    """Integration external profile all day"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["all_day"] = "all_day"


type IntegrationExternalProfileDay = Annotated[
    Annotated[IntegrationExternalProfileIntervals, Tag("IntegrationExternalProfileIntervals")]
    | Annotated[IntegrationExternalProfileAllDay, Tag("IntegrationExternalProfileAllDay")]
    | Annotated[OtherIntegrationExternalProfileDay, Tag("OtherIntegrationExternalProfileDay")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"intervals": "IntegrationExternalProfileIntervals", "all_day": "IntegrationExternalProfileAllDay"},
            "OtherIntegrationExternalProfileDay",
        )
    ),
]
"""Integration external profile day: one of its variants, by `type`; `OtherIntegrationExternalProfileDay` for one siteline doesn't know."""


class IntegrationExternalProfileInterval(ApiModel):
    """Integration external profile interval"""

    end: IntegrationExternalProfileTime
    start: IntegrationExternalProfileTime


class IntegrationExternalProfileIntervals(ApiModel):
    """Integration external profile intervals"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["intervals"] = "intervals"
    entries: list[IntegrationExternalProfileInterval]


class IntegrationExternalProfileSchedule(ApiModel):
    """Integration external profile schedule"""

    fri: IntegrationExternalProfileDay | None = None
    mon: IntegrationExternalProfileDay | None = None
    sat: IntegrationExternalProfileDay | None = None
    sun: IntegrationExternalProfileDay | None = None
    thu: IntegrationExternalProfileDay | None = None
    tue: IntegrationExternalProfileDay | None = None
    wed: IntegrationExternalProfileDay | None = None


class IntegrationExternalProfileTime(ApiModel):
    """Integration external profile time"""

    hour: float
    minute: float


class LightMotionEvent(ApiModel):
    """Floodlight has encountered motion"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["lightMotion"] = "lightMotion"
    device: Annotated[str, Field(description="The primary key of device")]
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class LightPartialWithReference(ApiModel):
    """Light partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["light"], Field(alias="modelKey", description="The model key of the light")] = "light"
    camera: Annotated[str | None, Field(description="Which camera is configured to be paired to this light.")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of light")]
    is_dark: Annotated[
        bool | None,
        Field(alias="isDark", description="Whether the light is currently sensing that it's in a dark scene."),
    ] = None
    is_light_force_enabled: Annotated[
        bool | None,
        Field(alias="isLightForceEnabled", description="Whether the light has its main LED currently force-enabled."),
    ] = None
    is_light_on: Annotated[
        bool | None, Field(alias="isLightOn", description="Whether the light has its main LED currently enabled.")
    ] = None
    is_pir_motion_detected: Annotated[
        bool | None,
        Field(alias="isPirMotionDetected", description="Whether the light PIR is currently detecting motion"),
    ] = None
    last_motion: Annotated[
        float | None,
        Field(
            alias="lastMotion", description="Unix timestamp of the last time the PIR motion-detection was triggered."
        ),
    ] = None
    light_device_settings: Annotated[LightDeviceSettings | None, Field(alias="lightDeviceSettings")] = None
    light_mode_settings: Annotated[LightModeSettings | None, Field(alias="lightModeSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class LightReference(ApiModel):
    """Light reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["light"], Field(alias="modelKey", description="The model key of the light")] = "light"
    id: Annotated[str, Field(description="The primary key of light")]


class LinkStationPartialWithReference(ApiModel):
    """Link station partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["linkstation"], Field(alias="modelKey", description="The model key of the linkstation")
    ] = "linkstation"
    alarm_hub: Annotated[AlarmHubStatus | None, Field(alias="alarmHub")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of linkStation")]
    is_alarm_hub: Annotated[
        bool | None, Field(alias="isAlarmHub", description="Whether the linkstation is an alarm hub.")
    ] = None
    last_event: Annotated[
        float | None, Field(alias="lastEvent", description="Timestamp when any last event was detected.")
    ] = None
    led_settings: Annotated[LinkStationLedSettings | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    thread_state: Annotated[LinkStationThreadState | None, Field(alias="threadState")] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class LinkStationReference(ApiModel):
    """Link station reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[
        Literal["linkstation"], Field(alias="modelKey", description="The model key of the linkstation")
    ] = "linkstation"
    id: Annotated[str, Field(description="The primary key of linkStation")]


type ModelUpdateEvent = DeviceEvent | EventChange | ExternalArmProfileChange
"""A model which was created, updated or removed: the first of these it matches."""


class NfcCardScannedEvent(ApiModel):
    """An NFC card was scanned at a device"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["nfcCardScanned"] = "nfcCardScanned"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: NfcMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class NfcMetadata(ApiModel):
    """NFC metadata"""

    nfc: FingerprintMetadataFingerprint


class NvrPartialWithReference(ApiModel):
    """NVR partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["nvr"], Field(alias="modelKey", description="The model key of the nvr")] = "nvr"
    arm_mode: Annotated[NvrArmMode | None, Field(alias="armMode")] = None
    doorbell_settings: Annotated[DoorbellSettings | None, Field(alias="doorbellSettings")] = None
    feature_flags: Annotated[NvrFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="GUID of the NVR")] = None
    id: Annotated[str, Field(description="The primary key of nvr")]
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    type: Annotated[str | None, Field(description="The NVR model name.")] = None


class NvrReference(ApiModel):
    """NVR reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["nvr"], Field(alias="modelKey", description="The model key of the nvr")] = "nvr"
    id: Annotated[str, Field(description="The primary key of nvr")]


class OtherDevice(ApiModel):
    """A variant of `Device` siteline doesn't know yet: its common fields."""

    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    model_key: Annotated[
        str,
        Field(
            alias="modelKey",
            json_schema_extra={
                "not": {
                    "enum": [
                        "aiport",
                        "aiprocessor",
                        "bridge",
                        "camera",
                        "chime",
                        "fob",
                        "light",
                        "linkstation",
                        "nvr",
                        "relay",
                        "sensor",
                        "siren",
                        "speaker",
                        "viewer",
                    ]
                }
            },
        ),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")]


class OtherDeviceBulk(ApiModel):
    """A variant of `DeviceBulk` siteline doesn't know yet: its common fields."""

    mac: Annotated[str, Field(description="The primary MAC address of the device.")]
    model_key: Annotated[
        str,
        Field(
            alias="modelKey",
            json_schema_extra={
                "not": {
                    "enum": [
                        "aiport",
                        "aiprocessor",
                        "bridge",
                        "camera",
                        "chime",
                        "fob",
                        "light",
                        "linkstation",
                        "nvr",
                        "relay",
                        "sensor",
                        "siren",
                        "speaker",
                        "viewer",
                    ]
                }
            },
        ),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")]


class OtherDeviceBulkPartialWithReference(ApiModel):
    """A variant of `DeviceBulkPartialWithReference` siteline doesn't know yet: its common fields."""

    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    model_key: Annotated[
        str,
        Field(
            alias="modelKey",
            json_schema_extra={
                "not": {
                    "enum": [
                        "aiport",
                        "aiprocessor",
                        "bridge",
                        "camera",
                        "chime",
                        "fob",
                        "light",
                        "linkstation",
                        "nvr",
                        "relay",
                        "sensor",
                        "siren",
                        "speaker",
                        "viewer",
                    ]
                }
            },
        ),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")] = None


class OtherDeviceBulkReference(ApiModel):
    """A variant of `DeviceBulkReference` siteline doesn't know yet: its common fields."""

    model_key: Annotated[
        str,
        Field(
            alias="modelKey",
            json_schema_extra={
                "not": {
                    "enum": [
                        "aiport",
                        "aiprocessor",
                        "bridge",
                        "camera",
                        "chime",
                        "fob",
                        "light",
                        "linkstation",
                        "nvr",
                        "relay",
                        "sensor",
                        "siren",
                        "speaker",
                        "viewer",
                    ]
                }
            },
        ),
    ]


class OtherDeviceChange(ApiModel):
    """A variant of `DeviceChange` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["add", "remove", "update"]}})]


class OtherDevicePartialWithReference(ApiModel):
    """A variant of `DevicePartialWithReference` siteline doesn't know yet: its common fields."""

    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    model_key: Annotated[
        str,
        Field(
            alias="modelKey",
            json_schema_extra={
                "not": {
                    "enum": [
                        "aiport",
                        "aiprocessor",
                        "bridge",
                        "camera",
                        "chime",
                        "fob",
                        "light",
                        "linkstation",
                        "nvr",
                        "relay",
                        "sensor",
                        "siren",
                        "speaker",
                        "viewer",
                    ]
                }
            },
        ),
    ]
    name: Annotated[str | None, Field(description="The name of the device.")] = None


class OtherDeviceReference(ApiModel):
    """A variant of `DeviceReference` siteline doesn't know yet: its common fields."""

    model_key: Annotated[
        str,
        Field(
            alias="modelKey",
            json_schema_extra={
                "not": {
                    "enum": [
                        "aiport",
                        "aiprocessor",
                        "bridge",
                        "camera",
                        "chime",
                        "fob",
                        "light",
                        "linkstation",
                        "nvr",
                        "relay",
                        "sensor",
                        "siren",
                        "speaker",
                        "viewer",
                    ]
                }
            },
        ),
    ]


class OtherDevicesChange(ApiModel):
    """A variant of `DevicesChange` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["add", "remove", "update"]}})]


class OtherEvent(ApiModel):
    """A variant of `Event` siteline doesn't know yet: its common fields."""

    device: Annotated[str, Field(description="The primary key of device")]
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]
    type: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "alarmHubBatteryConnected",
                        "alarmHubBatteryLow",
                        "alarmHubButtonPress",
                        "alarmHubDeviceTamper",
                        "alarmHubEntryClosed",
                        "alarmHubEntryOpened",
                        "alarmHubGlassBreak",
                        "alarmHubMotion",
                        "alarmHubRelaySwitched",
                        "alarmHubSmoke",
                        "alarmHubTamper",
                        "cameraDigitalInputChanged",
                        "fingerprintIdentified",
                        "lightMotion",
                        "motion",
                        "nfcCardScanned",
                        "relayInputChanged",
                        "ring",
                        "sensorAlarm",
                        "sensorBatteryLow",
                        "sensorButtonPressed",
                        "sensorClosed",
                        "sensorCoFault",
                        "sensorExtremeValues",
                        "sensorMotion",
                        "sensorOpened",
                        "sensorSmokeBatteryLow",
                        "sensorSmokeEndOfLife",
                        "sensorSmokeFault",
                        "sensorSmokeNeedsCleaning",
                        "sensorSmokeTest",
                        "sensorTamper",
                        "sensorVape",
                        "sensorWaterLeak",
                        "smartAudioDetect",
                        "smartDetectLine",
                        "smartDetectLoiterZone",
                        "smartDetectZone",
                    ]
                }
            }
        ),
    ]


class OtherEventChange(ApiModel):
    """A variant of `EventChange` siteline doesn't know yet: its common fields."""

    item: Event
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["add", "update"]}})]


class OtherExternalArmProfileChange(ApiModel):
    """A variant of `ExternalArmProfileChange` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["add", "remove", "update"]}})]


class OtherIntegrationExternalProfileDay(ApiModel):
    """A variant of `IntegrationExternalProfileDay` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["all_day", "intervals"]}})]


class RelayInputChangedEvent(ApiModel):
    """A relay input has changed state (circuit opened or closed)"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["relayInputChanged"] = "relayInputChanged"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: RelayInputChangedEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class RelayInputChangedEventMetadata(ApiModel):
    """Relay input changed event metadata"""

    input_channel: Annotated[
        CameraDigitalInputChangedEventMetadataInputChannel,
        Field(alias="inputChannel", description="The channel index of the relay input"),
    ]
    input_state: Annotated[
        CameraDigitalInputChangedEventMetadataInputState,
        Field(alias="inputState", description="The state of the relay input circuit"),
    ]


class RelayPartialWithReference(ApiModel):
    """Relay partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["relay"], Field(alias="modelKey", description="The model key of the relay")] = "relay"
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of relay")]
    inputs: list[RelayInput] | None = None
    led_settings: Annotated[RelayLedSettings | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    outputs: list[RelayOutput] | None = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class RelayReference(ApiModel):
    """Relay reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["relay"], Field(alias="modelKey", description="The model key of the relay")] = "relay"
    id: Annotated[str, Field(description="The primary key of relay")]


class RingEvent(ApiModel):
    """A device ring button has been pressed"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["ring"] = "ring"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorAlarmEvent(ApiModel):
    """Sensor has started or finished enduring an alarming state"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorAlarm"] = "sensorAlarm"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorAlarmEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorAlarmEventMetadata(ApiModel):
    """Sensor alarm event metadata"""

    alarm_type: Annotated[
        AlarmHubButtonPressEventMetadataAlarmType, Field(alias="alarmType", description="A type of sensor alarm")
    ]


class SensorBatteryLowEvent(ApiModel):
    """Sensor battery level is getting low"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorBatteryLow"] = "sensorBatteryLow"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorBatteryLowEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorBatteryLowEventMetadata(ApiModel):
    """Sensor battery low event metadata"""

    sensor_battery_percentage: Annotated[
        SensorBatteryLowEventMetadataSensorBatteryPercentage,
        Field(alias="sensorBatteryPercentage", description="Decimal value of the available sensor battery percentage"),
    ]


class SensorBatteryLowEventMetadataSensorBatteryPercentage(ApiModel):
    """Decimal value of the available sensor battery percentage"""

    number: float


class SensorButtonPressedEvent(ApiModel):
    """A sensor button has been pressed"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorButtonPressed"] = "sensorButtonPressed"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorButtonPressedEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorButtonPressedEventMetadata(ApiModel):
    """Sensor button pressed event metadata"""

    button: Annotated[AlarmHubButtonPressEventMetadataButton, Field(description="The button that was pressed")]


class SensorClosedEvent(ApiModel):
    """Sensor in a given mount type has entered a closed state"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorClosed"] = "sensorClosed"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorClosedEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorClosedEventMetadata(ApiModel):
    """Sensor closed event metadata"""

    sensor_mount_type: Annotated[SensorClosedEventMetadataSensorMountType, Field(alias="sensorMountType")]


class SensorClosedEventMetadataSensorMountType(ApiModel):
    """Sensor closed event metadata sensor mount type"""

    text: Annotated[
        Literal["door", "window", "garage", "leak", "none"] | str, Field(description="Mounting type of the sensor.")
    ]


class SensorCoFaultEvent(ApiModel):
    """CO sensor fault detected"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorCoFault"] = "sensorCoFault"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorExtremeValueEvent(ApiModel):
    """The value of a metric measured by a sensor has gone in or out of range"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorExtremeValues"] = "sensorExtremeValues"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorExtremeValueEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorExtremeValueEventMetadata(ApiModel):
    """Sensor extreme value event metadata"""

    sensor_type: Annotated[
        SensorExtremeValueEventMetadataSensorType,
        Field(alias="sensorType", description="Name of the metric measured by the sensor"),
    ]
    sensor_value: Annotated[SensorExtremeValueEventMetadataSensorValue, Field(alias="sensorValue")]
    status: SensorExtremeValueEventMetadataStatus


class SensorExtremeValueEventMetadataSensorType(ApiModel):
    """Name of the metric measured by the sensor"""

    text: (
        Literal[
            "temperature",
            "light",
            "humidity",
            "aqi",
            "vape",
            "tvoc",
            "pm1p0",
            "pm2p5",
            "pm4p0",
            "pm10p0",
            "nox",
            "co2",
            "voc",
        ]
        | str
    )


class SensorExtremeValueEventMetadataSensorValue(ApiModel):
    """Sensor extreme value event metadata sensor value"""

    text: Annotated[float, Field(description="Decimal value of the metric measured by the sensor")]


class SensorExtremeValueEventMetadataStatus(ApiModel):
    """Sensor extreme value event metadata status"""

    text: Annotated[
        Literal["neutral", "low", "safe", "high", "unknown"] | str,
        Field(description="What range does the measured metric fall into"),
    ]


class SensorMotionEvent(ApiModel):
    """Sensor has started or finished detecting motion"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorMotion"] = "sensorMotion"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorOpenEvent(ApiModel):
    """Sensor in a given mount type has entered an open state"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorOpened"] = "sensorOpened"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorClosedEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorPartialWithReference(ApiModel):
    """Sensor partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["sensor"], Field(alias="modelKey", description="The model key of the sensor")] = (
        "sensor"
    )
    alarm_settings: Annotated[AlarmSettings | None, Field(alias="alarmSettings")] = None
    alarm_triggered_at: Annotated[
        float | None,
        Field(
            alias="alarmTriggeredAt",
            description="Unix timestamp when the smoke or carbon monoxide alarm was triggered, nullable.",
        ),
    ] = None
    arm_profile_ids: Annotated[
        list[str] | None,
        Field(
            alias="armProfileIds",
            description="When `scheduleMode` is `when_armed`, restricts armed-mode detection to these arm profile ids. Empty or null = all profiles.",
        ),
    ] = None
    battery_status: Annotated[BatteryStatus | None, Field(alias="batteryStatus")] = None
    external_leak_detected_at: Annotated[
        float | None,
        Field(
            alias="externalLeakDetectedAt",
            description="Unix timestamp when the sensor detected an external water leak, nullable.",
        ),
    ] = None
    feature_flags: Annotated[SensorFeatureFlags | None, Field(alias="featureFlags")] = None
    glass_break_settings: Annotated[GlassBreakSettings | None, Field(alias="glassBreakSettings")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    has_custom_sensitivity_when_armed: Annotated[
        bool | None,
        Field(
            alias="hasCustomSensitivityWhenArmed",
            description="When true, glass break and motion both use their respective `sensitivityWhenArmed` value while the system is armed.",
        ),
    ] = None
    humidity_settings: Annotated[HumiditySettings | None, Field(alias="humiditySettings")] = None
    id: Annotated[str, Field(description="The primary key of sensor")]
    is_motion_detected: Annotated[
        bool | None, Field(alias="isMotionDetected", description="Whether sensor is currently detecting the motion.")
    ] = None
    is_mounted_incorrectly: Annotated[
        bool | None,
        Field(
            alias="isMountedIncorrectly",
            description="Whether the sensor reports an incorrect mounting orientation (e.g. upside down), null if the sensor doesn't support orientation reporting or hasn't reported yet.",
        ),
    ] = None
    is_opened: Annotated[
        bool | None, Field(alias="isOpened", description="Whether the door/window/garage is opened.")
    ] = None
    leak_detected_at: Annotated[
        float | None,
        Field(alias="leakDetectedAt", description="Unix timestamp when the sensor detected a water leak, nullable."),
    ] = None
    leak_settings: Annotated[LeakSettings | None, Field(alias="leakSettings")] = None
    light_settings: Annotated[LightSettings | None, Field(alias="lightSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    motion_detected_at: Annotated[
        float | None, Field(alias="motionDetectedAt", description="Unix timestamp when the last motion was detected.")
    ] = None
    motion_settings: Annotated[MotionSettings | None, Field(alias="motionSettings")] = None
    mount_type: Annotated[
        Literal["door", "window", "garage", "leak", "none"] | str | None,
        Field(alias="mountType", description="Mounting type of the sensor."),
    ] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    open_status_changed_at: Annotated[
        float | None,
        Field(
            alias="openStatusChangedAt",
            description="Unix timestamp when the door/window/garage was last opened or closed, nullable.",
        ),
    ] = None
    schedule_mode: Annotated[
        Literal["always", "when_armed"] | str | None,
        Field(
            alias="scheduleMode",
            description="When armed-mode detection runs: `always` or only `when_armed`. Applies to both glass break and motion together.",
        ),
    ] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    stats: SensorStats | None = None
    tampering_detected_at: Annotated[
        float | None,
        Field(alias="tamperingDetectedAt", description="Unix timestamp when the sensor detected tampering, nullable."),
    ] = None
    temperature_settings: Annotated[TemperatureSettings | None, Field(alias="temperatureSettings")] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class SensorReference(ApiModel):
    """Sensor reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["sensor"], Field(alias="modelKey", description="The model key of the sensor")] = (
        "sensor"
    )
    id: Annotated[str, Field(description="The primary key of sensor")]


class SensorSmokeBatteryLowEvent(ApiModel):
    """Smoke/CO detector internal battery is low (replacement required)"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorSmokeBatteryLow"] = "sensorSmokeBatteryLow"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorSmokeEndOfLifeEvent(ApiModel):
    """Smoke/CO detector has reached end of service life"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorSmokeEndOfLife"] = "sensorSmokeEndOfLife"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorSmokeFaultEvent(ApiModel):
    """Smoke sensor fault detected"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorSmokeFault"] = "sensorSmokeFault"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorSmokeNeedsCleaningEvent(ApiModel):
    """Smoke sensor requires cleaning"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorSmokeNeedsCleaning"] = "sensorSmokeNeedsCleaning"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorSmokeTestEvent(ApiModel):
    """Smoke detector test has been initiated"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorSmokeTest"] = "sensorSmokeTest"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorSmokeTestEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorSmokeTestEventMetadata(ApiModel):
    """Sensor smoke test event metadata"""

    source: Literal["remote", "local"] | str | None = None


class SensorTamperEvent(ApiModel):
    """Sensor tamper has been detected"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorTamper"] = "sensorTamper"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorVapeEvent(ApiModel):
    """Sensor has detected vape"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorVape"] = "sensorVape"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SensorWaterLeakEvent(ApiModel):
    """Water leak in the given mount point has started or ended"""

    _tags: ClassVar[tuple[str, ...]] = (
        "type",
        "model_key",
    )

    model_key: Annotated[Literal["event"], Field(alias="modelKey", description="The model key of the event")] = "event"
    type: Literal["sensorWaterLeak"] = "sensorWaterLeak"
    device: Annotated[str, Field(description="The primary key of device")]
    end: Annotated[float | None, Field(description="Unix timestamp of the end time of the event.")] = None
    id: Annotated[str, Field(description="The primary key of event")]
    metadata: SensorClosedEventMetadata
    start: Annotated[float, Field(description="Unix timestamp of the start time of the event.")]


class SirenPartialWithReference(ApiModel):
    """Siren partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["siren"], Field(alias="modelKey", description="The model key of the siren")] = "siren"
    connection_type: Annotated[
        Literal["ucp4", "lora"] | str | None,
        Field(alias="connectionType", description="The connection type of the siren."),
    ] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of siren")]
    led_settings: Annotated[SirenLedSettingsExternal | None, Field(alias="ledSettings")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    siren_status: Annotated[SirenStatus | None, Field(alias="sirenStatus")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    volume: Annotated[int | None, Field(description="Volume: a number from 1-100.")] = None
    wireless_connection_state: Annotated[WirelessConnectionState | None, Field(alias="wirelessConnectionState")] = None


class SirenReference(ApiModel):
    """Siren reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["siren"], Field(alias="modelKey", description="The model key of the siren")] = "siren"
    id: Annotated[str, Field(description="The primary key of siren")]


class SpeakerPartialWithReference(ApiModel):
    """Speaker partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["speaker"], Field(alias="modelKey", description="The model key of the speaker")] = (
        "speaker"
    )
    feature_flags: Annotated[SpeakerFeatureFlags | None, Field(alias="featureFlags")] = None
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of speaker")]
    is_mic_enabled: Annotated[
        bool | None, Field(alias="isMicEnabled", description="Whether or not the microphone on the speaker is enabled.")
    ] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    mic_volume: Annotated[int | None, Field(alias="micVolume", description="Mic volume: a number from 0-100.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    speaker_state: Annotated[SpeakerState | None, Field(alias="speakerState")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None
    volume: Annotated[int | None, Field(description="Speaker volume: a number from 0-100.")] = None


class SpeakerReference(ApiModel):
    """Speaker reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["speaker"], Field(alias="modelKey", description="The model key of the speaker")] = (
        "speaker"
    )
    id: Annotated[str, Field(description="The primary key of speaker")]


class ViewerPartialWithReference(ApiModel):
    """Viewer partial with reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["viewer"], Field(alias="modelKey", description="The model key of the viewer")] = (
        "viewer"
    )
    guid: Annotated[str | None, Field(description="Stable identifier for the device model.")] = None
    id: Annotated[str, Field(description="The primary key of viewer")]
    liveview: Annotated[str | None, Field(description="The primary key of liveview")] = None
    mac: Annotated[str | None, Field(description="The primary MAC address of the device.")] = None
    name: Annotated[str | None, Field(description="The name of the device.")] = None
    state: Annotated[
        Literal["CONNECTED", "CONNECTING", "DISCONNECTED"] | str | None,
        Field(description="Connection state of the device."),
    ] = None
    stream_limit: Annotated[
        float | None, Field(alias="streamLimit", description="Count of maximum supported parallel live streams.")
    ] = None
    type: Annotated[str | None, Field(description="The device model name.")] = None


class ViewerReference(ApiModel):
    """Viewer reference"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["viewer"], Field(alias="modelKey", description="The model key of the viewer")] = (
        "viewer"
    )
    id: Annotated[str, Field(description="The primary key of viewer")]

from siteline import UniFiProtect
from siteline.protect.models import CameraSmartDetectZoneEvent, EventAdd, RingEvent

with UniFiProtect.from_config() as protect, protect.subscriptions.events() as events:
    for message in events:  # each event, as it starts and as it changes
        if not isinstance(message, EventAdd):
            continue
        match message.item:
            case RingEvent(device=camera_id):
                print("Doorbell rang:", camera_id)
            case CameraSmartDetectZoneEvent(smart_detect_types=kinds):
                print("Seen:", kinds)
            case _:
                pass

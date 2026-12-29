# UniFi Protect

UniFi Protect runs on the same console as UniFi Network, and records its cameras and runs its doorbells, lights, sensors and alarms. `UniFiProtect` covers its Integration API. [Compatibility](compatibility.md) names the release it was modeled on.

> [!NOTE]
> siteline's Protect support is checked only against the spec's own examples, not a console with Protect devices. If a call fails on yours, [report it](https://github.com/slatecipher/siteline/issues/new?template=protect.yml).

## Connecting to Protect

Protect takes the same address, key pin and API key as UniFi Network, so a console `siteline setup` saved works as it is:

<!-- docs_src/protect/cameras.py -->
```python
from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:  # the console `siteline setup` saved
    print("Protect", protect.info.get().application_version)  # GET /meta/info
    for camera in protect.cameras.list():  # GET /cameras
        print(f"{camera.name}: {camera.type}, {camera.state}")
```

To pass them yourself, use `local()`, as for UniFi Network:

<!-- docs_src/protect/local.py -->
```python
import os

from siteline import ApiKey, UniFiProtect, console_key

protect = UniFiProtect.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with protect:
    print(protect.nvr.get().name)  # GET /nvrs: a console has one recorder
```

`cloud()` works too, through Ubiquiti's cloud connector. See [Connecting to a console](connecting.md).

Each list returns every item at once: Protect's lists have no pages.

## Changing a device's settings

To change some of a device's settings and keep the rest, pass its model's `...Patch` to `edit()`:

<!-- docs_src/protect/edit.py -->
```python
from siteline import UniFiProtect
from siteline.protect.models import LightPatch

with UniFiProtect.from_config() as protect:
    light = next(light for light in protect.lights.list() if light.name == "Driveway")
    # PATCH /lights/{id}: only the settings given change
    light = protect.lights.edit(light.id, LightPatch(is_light_force_enabled=True))
    print(light.is_light_on)
```

Only the fields you set are sent. Every kind of device has `get()`, `edit()` and `list()`, from cameras to chimes and viewers.

## Acting on a device

Some methods act on the world, such as a siren's test sound:

<!-- docs_src/protect/siren.py -->
```python
from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:
    siren = protect.sirens.list()[0]
    protect.sirens.test_sound(siren.id, volume=20)  # POST /sirens/{id}/test-sound
```

Others sound a siren, switch a relay's output, set off the alarm manager, or turn a PTZ camera. The [API reference](reference.md#protect-methods) lists them.

> [!WARNING]
> A relay's output can unlock a door or open a gate, and arming or disarming changes what sets off the alarm. Their AI tools are marked destructive, so a model gets them only with `--access destructive` or `--access protect=destructive`.

## Taking a snapshot

To save what a camera sees now, call `cameras.snapshot()`, which returns a JPEG's bytes:

<!-- docs_src/protect/snapshot.py -->
```python
from pathlib import Path

from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:
    camera = protect.cameras.list()[0]
    jpeg = protect.cameras.snapshot(camera.id, high_quality=True)  # GET /cameras/{id}/snapshot
    Path(f"{camera.name}.jpg").write_bytes(jpeg)
```

For a camera's package camera, pass `channel="package"`. Protect answers 503 when the camera is offline.

## Following events

To act on events as they happen, such as a doorbell's ring, open a subscription. It needs the `ws` extra:

```bash
pip install "siteline[ws]"
```

<!-- docs_src/protect/events.py -->
```python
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
```

Each message is decoded as it arrives. The loop ends when Protect closes the session.

- **`devices()`** follows every device's changes.
- **`updates("camera", "event")`** follows the kinds of model you name, in one session.

## Reading a stream's URL

An RTSPS stream's URL shows as `**********`, since anyone with it can watch the camera. To read it in Python, call `.get_secret_value()`:

<!-- docs_src/protect/streams.py -->
```python
from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:
    camera = protect.cameras.list()[0]
    streams = protect.cameras.create_rtsps_streams(
        camera.id, ["high"]
    )  # POST /cameras/{id}/rtsps-stream
    print(streams.high)  # **********
    if streams.high:
        url = streams.high.get_secret_value()  # hand it to your recorder, never to a log
```

A talkback session's URL, and users' names and emails, are hidden the same way. AI tools only ever see the mask.

## Handling Protect's errors

To know why Protect refused a request, pass the `StatusError` to `protect_error()`:

<!-- docs_src/protect/errors.py -->
```python
from clientx import StatusError
from siteline import UniFiProtect
from siteline.protect import protect_error
from siteline.protect.models import ConsoleError, ProtectError

with UniFiProtect.from_config() as protect:
    camera = protect.cameras.list()[0]
    try:
        session = protect.cameras.start_talkback(camera.id)
    except StatusError as error:
        match protect_error(error):
            case ProtectError(name=name, error=reason):
                print(f"Protect said: {reason} ({name})")
            case ConsoleError():
                print("The console refused the API key")
            case None if error.response.status_code == 409:  # no body
                print("Someone is already talking through", camera.name)
            case _:
                raise
```

Some answers have no body, so their status is the reason:

- **409** from `start_talkback()`: another session is open on the camera.
- **503** from `snapshot()`, a relay's or an alarm hub's output: the device is offline.

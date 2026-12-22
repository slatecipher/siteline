"""Every HTTP operation of Protect's spec, called through both clients.

For each operation, a call: it must send the method and path the spec
gives, with the body built from the spec's example equal to that example,
and decode the spec's example answer. The table must cover the spec's
operations exactly, but its three WebSocket subscriptions, which
`test_protect_subscriptions.py` covers.
"""

import inspect
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

import httpx2
import pytest

from siteline import ApiKey, AsyncUniFiProtect, UniFiProtect

ID = "66d0a3c8007ef303e4001234"  # every ID in a path
SLOT = 1  # every slot and output channel in a path

type Call = Callable[[Any, Any], Any]
type Serve = Callable[..., httpx2.MockTransport]
type Example = Callable[[dict[str, Any]], Any]


@dataclass(frozen=True)
class Op:
    """One call: what it runs, and what it should send, if not the example."""

    call: Call
    sent: object = "example"  # the JSON body expected: the example, or this
    query: list[tuple[str, str]] = field(default_factory=list[tuple[str, str]])
    jpeg: bytes | None = None  # an answer that's an image, not JSON


JPEG = b"\xff\xd8\xff\xe0"


def device(area: str, path: str) -> dict[str, Op]:
    """Return a device's get, edit and list, which every kind of device has."""
    return {
        f"GET /v1/{path}/{{id}}": Op(lambda a, _: getattr(a, area).get(ID)),
        f"PATCH /v1/{path}/{{id}}": Op(lambda a, e: getattr(a, area).edit(ID, e)),
        f"GET /v1/{path}": Op(lambda a, _: getattr(a, area).list()),
    }


OPERATIONS: dict[str, Op] = {
    "GET /v1/meta/info": Op(lambda a, _: a.info.get()),
    "GET /v1/nvrs": Op(lambda a, _: a.nvr.get()),
    **device("viewers", "viewers"),
    **device("lights", "lights"),
    **device("sensors", "sensors"),
    **device("fobs", "fobs"),
    **device("bridges", "bridges"),
    **device("link_stations", "link-stations"),
    **device("chimes", "chimes"),
    **device("alarm_hubs", "alarm-hubs"),
    **device("relays", "relays"),
    **device("sirens", "sirens"),
    **device("speakers", "speakers"),
    **device("cameras", "cameras"),
    # Live views
    "GET /v1/liveviews/{id}": Op(lambda a, _: a.live_views.get(ID)),
    "PATCH /v1/liveviews/{id}": Op(lambda a, e: a.live_views.edit(ID, e)),
    "GET /v1/liveviews": Op(lambda a, _: a.live_views.list()),
    "POST /v1/liveviews": Op(lambda a, e: a.live_views.create(e)),
    # Cameras
    "POST /v1/cameras/{id}/ptz/patrol/start/{slot}": Op(lambda a, _: a.cameras.ptz.start_patrol(ID, SLOT)),
    "POST /v1/cameras/{id}/ptz/patrol/stop": Op(lambda a, _: a.cameras.ptz.stop_patrol(ID)),
    "POST /v1/cameras/{id}/ptz/goto/{slot}": Op(lambda a, _: a.cameras.ptz.go_to_preset(ID, SLOT)),
    "POST /v1/cameras/{id}/rtsps-stream": Op(lambda a, e: a.cameras.create_rtsps_streams(ID, e["qualities"])),
    "DELETE /v1/cameras/{id}/rtsps-stream": Op(
        lambda a, _: a.cameras.remove_rtsps_streams(ID, ["high", "low"]),
        query=[("qualities", "high"), ("qualities", "low")],
    ),
    "GET /v1/cameras/{id}/rtsps-stream": Op(lambda a, _: a.cameras.rtsps_streams(ID)),
    "GET /v1/cameras/{id}/snapshot": Op(
        lambda a, _: a.cameras.snapshot(ID, channel="package", high_quality=True),
        query=[("channel", "package"), ("highQuality", "true")],
        jpeg=JPEG,
    ),
    "POST /v1/cameras/{id}/disable-mic-permanently": Op(lambda a, _: a.cameras.disable_mic_permanently(ID)),
    "POST /v1/cameras/{id}/talkback-session": Op(lambda a, _: a.cameras.start_talkback(ID)),
    # Device actions
    "POST /v1/sirens/{id}/play": Op(lambda a, e: a.sirens.play(ID, duration=e["duration"])),
    "POST /v1/sirens/{id}/stop": Op(lambda a, _: a.sirens.stop(ID)),
    "POST /v1/sirens/{id}/test-sound": Op(lambda a, e: a.sirens.test_sound(ID, volume=e["volume"])),
    "POST /v1/speakers/{id}/test-sound": Op(lambda a, e: a.speakers.test_sound(ID, volume=e["volume"])),
    "POST /v1/speakers/{id}/stop-siren": Op(lambda a, _: a.speakers.stop_siren(ID)),
    "POST /v1/relays/{id}/outputs/{outputId}/activate": Op(
        lambda a, e: a.relays.activate_output(ID, SLOT, state=e["state"], pulse_duration=e["pulseDuration"])
    ),
    "POST /v1/alarm-hubs/{id}/outputs/{outputId}/trigger": Op(
        lambda a, e: a.alarm_hubs.trigger_output(ID, SLOT, enable=e["enable"], delay=e["delay"], duration=e["duration"])
    ),
    # Arm profiles and the alarm manager
    "GET /v1/arm-profiles": Op(lambda a, _: a.arm_profiles.list()),
    "POST /v1/arm-profiles": Op(lambda a, e: a.arm_profiles.create(e)),
    "PATCH /v1/arm-profiles/settings": Op(lambda a, e: a.arm_profiles.select(e["armProfileId"])),
    "PATCH /v1/arm-profiles/{id}": Op(lambda a, e: a.arm_profiles.edit(ID, e)),
    "DELETE /v1/arm-profiles/{id}": Op(lambda a, _: a.arm_profiles.delete(ID)),
    "POST /v1/arm-profiles/enable": Op(lambda a, _: a.arm_profiles.arm()),
    "POST /v1/arm-profiles/disable": Op(lambda a, _: a.arm_profiles.disarm()),
    "GET /v1/external/arm-profiles": Op(lambda a, _: a.arm_profiles.external.list()),
    "POST /v1/external/arm-profiles": Op(lambda a, e: a.arm_profiles.external.create(e)),
    "GET /v1/external/arm-profiles/{id}": Op(lambda a, _: a.arm_profiles.external.get(ID)),
    "PATCH /v1/external/arm-profiles/{id}": Op(lambda a, e: a.arm_profiles.external.edit(ID, e)),
    "DELETE /v1/external/arm-profiles/{id}": Op(lambda a, _: a.arm_profiles.external.delete(ID)),
    "POST /v1/external/arm-profiles/{id}/actions/arm": Op(lambda a, _: a.arm_profiles.external.arm(ID)),
    "POST /v1/external/arm-profiles/{id}/actions/disarm": Op(lambda a, _: a.arm_profiles.external.disarm(ID)),
    "POST /v1/alarm-manager/webhook/{id}": Op(lambda a, _: a.alarm_manager.trigger(ID)),
    # Files, users, point of sale
    "POST /v1/files/{fileType}": Op(lambda a, _: a.files.upload("animations", b"GIF89a"), sent=b"GIF89a"),
    "GET /v1/files/{fileType}": Op(lambda a, _: a.files.list("animations")),
    "GET /v1/users/{id}": Op(lambda a, _: a.users.get(ID)),
    "GET /v1/users": Op(lambda a, _: a.users.list()),
    "GET /v1/ulp-users/{id}": Op(lambda a, _: a.identity_users.get(ID)),
    "GET /v1/ulp-users": Op(lambda a, _: a.identity_users.list()),
    "POST /v1/pos/cameras/{id}/transactions": Op(lambda a, e: a.pos.record(ID, e)),
}


def operations(spec: Mapping[str, Any]) -> dict[str, Mapping[str, Any]]:
    """The spec's HTTP operations, by method and path."""
    return {
        f"{method.upper()} {path}": operation
        for path, item in spec["paths"].items()
        for method, operation in item.items()
        if not path.startswith("/v1/subscribe/")
    }


def test_the_table_covers_every_operation(protect_spec: Mapping[str, Any]) -> None:
    assert set(OPERATIONS) == set(operations(protect_spec))
    assert len(OPERATIONS) == 80


def schema_of(operation: Mapping[str, Any], part: str) -> dict[str, Any] | None:
    if part == "request":
        content = operation.get("requestBody", {}).get("content", {})
    else:
        response = next((operation["responses"][code] for code in ("200", "201") if code in operation["responses"]), {})
        content = response.get("content", {})
    return content.get("application/json", {}).get("schema")


def call(name: str, protect_spec: Mapping[str, Any], protect_example: Example) -> tuple[Op, Any, object]:
    """Return the operation's call, the example it sends, and its answer."""
    op = OPERATIONS[name]
    operation = operations(protect_spec)[name]
    request = schema_of(operation, "request")
    response = schema_of(operation, "response")
    if op.jpeg is not None:
        answer: object = httpx2.Response(200, content=op.jpeg, headers={"Content-Type": "image/jpeg"})
    else:
        answer = None if response is None else protect_example(response)
    return op, None if request is None else protect_example(request), answer


def check(name: str, op: Op, body: object, answer: object, sent: list[httpx2.Request], result: object) -> None:
    method, path = name.split(" ", 1)
    (request,) = sent
    assert request.method == method
    path = path.replace("{fileType}", "animations")
    path = re.sub(r"\{(slot|outputId)\}", str(SLOT), path).replace("{id}", ID)
    assert request.url.path == "/proxy/protect/integration" + path
    assert request.url.params.multi_items() == op.query
    if isinstance(op.sent, bytes):  # a file, in a multipart form
        assert request.headers["Content-Type"].startswith("multipart/form-data")
        assert b'name="file"' in request.content
        assert op.sent in request.content
    elif op.sent == "example" and body is None:
        assert request.content == b""
    else:
        assert json.loads(request.content) == (body if op.sent == "example" else op.sent)
    if op.jpeg is not None:
        assert result == op.jpeg
    else:
        assert (result is None) == (answer is None)


@pytest.mark.parametrize("name", sorted(OPERATIONS))
def test_sync(
    name: str, protect_spec: Mapping[str, Any], protect_example: Example, serve: Serve, sent: list[httpx2.Request]
) -> None:
    op, body, answer = call(name, protect_spec, protect_example)
    with UniFiProtect.local("192.0.2.1", auth=ApiKey("key"), transport=serve(answer)) as api:
        result = op.call(api, body)
    check(name, op, body, answer, sent, result)
    assert sent[0].headers["X-API-KEY"] == "key"


@pytest.mark.anyio
@pytest.mark.parametrize("name", sorted(OPERATIONS))
async def test_async(
    name: str, protect_spec: Mapping[str, Any], protect_example: Example, serve: Serve, sent: list[httpx2.Request]
) -> None:
    op, body, answer = call(name, protect_spec, protect_example)
    async with AsyncUniFiProtect.local("192.0.2.1", auth=ApiKey("key"), transport=serve(answer)) as api:
        pending = op.call(api, body)
        assert inspect.isawaitable(pending)
        result = await pending
    check(name, op, body, answer, sent, result)

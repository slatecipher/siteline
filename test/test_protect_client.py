"""Protect's client: its errors, its tools' snapshot and their hints."""

import json
import os
from pathlib import Path
from typing import Any

import pytest
from clientx import StatusError
from clientx.tools import list_tools
from pydantic import TypeAdapter

from siteline import ApiKey, AsyncUniFiProtect, UniFiProtect
from siteline.protect import models as m
from siteline.protect import protect_error

SNAPSHOT = Path(__file__).resolve().parent / "snapshots" / "protect_tools.json"
ID = "66d0a3c8007ef303e4001234"
type Serve = Any


def test_protect_error_reads_protects_answer(serve: Serve) -> None:
    body = {"error": "'id' is required", "name": "BAD_REQUEST"}
    with (
        UniFiProtect.local("192.0.2.1", auth=ApiKey("key"), transport=serve(body, 400)) as api,
        pytest.raises(StatusError) as caught,
    ):
        api.cameras.get(ID)
    assert protect_error(caught.value) == m.ProtectError(error="'id' is required", name="BAD_REQUEST")


def test_an_answer_without_a_body_has_no_explanation(serve: Serve) -> None:
    with (
        UniFiProtect.local("192.0.2.1", auth=ApiKey("key"), transport=serve(None, 409)) as api,
        pytest.raises(StatusError) as caught,
    ):
        api.cameras.start_talkback(ID)
    assert caught.value.response.status_code == 409
    assert protect_error(caught.value) is None


def test_an_unknown_model_name_raises_attribute_error() -> None:
    with pytest.raises(AttributeError, match="Doorlock"):
        _ = m.Doorlock  # pyright: ignore[reportAttributeAccessIssue]


def test_an_update_message_built_in_code_keeps_its_kind() -> None:
    item = {"id": ID, "modelKey": "event", "type": "ring", "start": 1, "device": ID}
    message = m.EventUpdate.model_validate({"type": "update", "item": item})
    assert TypeAdapter(m.UpdateMessage).validate_python(message) is message


def snapshot() -> list[dict[str, Any]]:
    return [
        {
            "name": tool.name,
            "tags": list(tool.tags),
            "hints": {"read_only": tool.read_only, "destructive": tool.destructive, "idempotent": tool.idempotent},
            "description": tool.description,
            "input_schema": tool.input_schema,
        }
        for tool in list_tools(AsyncUniFiProtect.local("192.0.2.1", auth=ApiKey("key")))
    ]


def test_the_tools_match_the_snapshot() -> None:
    # Every tool's name, hints, description and arguments, as a model sees
    # them. To accept a change, after reading it as a model would:
    # SITELINE_UPDATE_SNAPSHOT=1 uv run pytest test/test_protect_client.py
    current = json.dumps(snapshot(), indent=2, ensure_ascii=False) + "\n"
    if os.environ.get("SITELINE_UPDATE_SNAPSHOT"):
        SNAPSHOT.write_text(current)
    assert current == SNAPSHOT.read_text()


def test_every_tool_is_described() -> None:
    for tool in snapshot():
        assert tool["description"], tool["name"]
        for name, argument in tool["input_schema"]["properties"].items():
            assert argument.get("description"), f"{tool['name']}({name})"


# What acts on the world: a sound, a door, an alarm, a camera turning.
ACTIONS = {
    "alarm_hubs_trigger_output",
    "alarm_manager_trigger",
    "cameras_ptz_start_patrol",
    "relays_activate_output",
    "sirens_play",
    "sirens_test_sound",
    "speakers_test_sound",
}


def test_physical_actions_are_destructive_and_not_idempotent() -> None:
    hints = {tool["name"]: tool["hints"] for tool in snapshot()}
    for name in ACTIONS:
        assert hints[name] == {"read_only": False, "destructive": True, "idempotent": False}, name


def test_only_adds_are_writes_that_arent_destructive() -> None:
    writes = [tool for tool in snapshot() if not tool["hints"]["read_only"]]
    adds = {tool["name"] for tool in writes if not tool["hints"]["destructive"]}
    assert adds == {
        "arm_profiles_create",
        "arm_profiles_external_create",
        "cameras_create_rtsps_streams",
        "cameras_start_talkback",
        "live_views_create",
        "pos_record",
    }


def test_a_snapshot_and_an_upload_are_not_tools() -> None:
    names = {tool["name"] for tool in snapshot()}
    assert not names & {"cameras_snapshot", "files_upload"}
    assert len(names) == 78

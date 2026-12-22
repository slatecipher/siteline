"""Protect's models: each decodes the spec's own example, and stays open.

There are no live samples (no Protect devices to read), so each model's
example is built from the spec: each field's first `examples` entry, or a
value of its type. A model must decode it and dump it back unchanged.
"""

import json
from collections.abc import Callable
from pathlib import Path
from typing import Any, cast

import pytest
from pydantic import TypeAdapter

from siteline._model_base import MASK
from siteline.protect import models as m

ROOT = Path(__file__).resolve().parent.parent
SPEC = json.loads((ROOT / "spec" / "protect.json").read_text())
SCHEMAS: dict[str, Any] = SPEC["components"]["schemas"]

type Json = Any
type Example = Callable[[dict[str, Any]], Json]


def same(sent: Json, dumped: Json) -> bool:
    """Return whether a dump holds what was decoded; a mask matches anything."""
    if dumped == MASK:
        return True
    if isinstance(sent, dict) and isinstance(dumped, dict):
        sent_dict, dumped_dict = cast("dict[str, Json]", sent), cast("dict[str, Json]", dumped)
        return sent_dict.keys() == dumped_dict.keys() and all(same(v, dumped_dict[k]) for k, v in sent_dict.items())
    if isinstance(sent, list) and isinstance(dumped, list):
        sent_list, dumped_list = cast("list[Json]", sent), cast("list[Json]", dumped)
        return len(sent_list) == len(dumped_list) and all(map(same, sent_list, dumped_list))
    return sent == dumped


def models() -> list[tuple[str, Any]]:
    """Return each named schema that has a model, with the model."""
    found: list[tuple[str, Any]] = []
    for title in sorted(SCHEMAS):
        name = title[:1].upper() + title[1:]
        name = {"ulpUser": "IdentityUser", "integrationExternalArmProfileEvent": "ExternalArmProfileChange"}.get(
            title, name
        )
        if name in m.__all__:
            found.append((title, getattr(m, name)))
    return found


MODELS = models()


def test_most_schemas_have_a_model() -> None:
    # The rest are plain types, such as `cameraId`, written inline.
    assert len(MODELS) > 150


@pytest.mark.parametrize(("title", "model"), MODELS, ids=[title for title, _ in MODELS])
def test_each_model_decodes_the_specs_example(title: str, model: Any, protect_example: Example) -> None:
    sent = protect_example(SCHEMAS[title])
    adapter: TypeAdapter[Any] = TypeAdapter(model)
    dumped = adapter.dump_python(adapter.validate_python(sent), mode="json", by_alias=True, exclude_unset=True)
    assert same(sent, dumped), f"{title}: sent {sent}, dumped {dumped}"


@pytest.mark.parametrize(("title", "model"), MODELS, ids=[title for title, _ in MODELS])
def test_each_dump_matches_its_json_schema_as_tools_see_it(title: str, model: Any, protect_example: Example) -> None:
    # MCP clients check a tool's result against its output schema, which
    # ClientX writes with Python names. A union's fallback must not match
    # what a known variant does, or the schema's `oneOf` fails.
    import jsonschema  # noqa: PLC0415

    adapter: TypeAdapter[Any] = TypeAdapter(model)
    result = adapter.dump_python(adapter.validate_python(protect_example(SCHEMAS[title])), mode="json", by_alias=False)
    jsonschema.validate(result, adapter.json_schema(mode="serialization", by_alias=False))


def test_a_device_decodes_by_its_model_key(protect_example: Example) -> None:
    camera = TypeAdapter(m.Device).validate_python(protect_example(SCHEMAS["camera"]))
    assert isinstance(camera, m.Camera)


def test_an_unknown_device_decodes_to_other_device(protect_example: Example) -> None:
    sample = {**protect_example(SCHEMAS["camera"]), "modelKey": "doorlock"}
    device = TypeAdapter(m.Device).validate_python(sample)
    assert isinstance(device, m.OtherDevice)
    assert device.model_key == "doorlock"
    assert device.mac == sample["mac"]


def test_a_const_tag_is_sent_when_built_in_code() -> None:
    message = m.LcdMessageCustomMessage(text="Back at 5")
    assert message.model_dump(mode="json", by_alias=True, exclude_unset=True) == {
        "type": "CUSTOM_MESSAGE",
        "text": "Back at 5",
    }


@pytest.mark.parametrize(
    ("model", "schema", "fields"),
    [
        (m.User, "user", ["name", "first_name", "last_name", "email"]),
        (m.IdentityUser, "ulpUser", ["first_name", "last_name", "full_name", "email"]),
        (m.TalkbackSession, "talkbackSession", ["url"]),
        (m.ExistingRtspsStreams, "existingRtspsStreams", ["high", "medium", "low", "package"]),
    ],
)
def test_personal_data_and_stream_urls_are_redacted(
    model: Any, schema: str, fields: list[str], protect_example: Example
) -> None:
    sample = protect_example(SCHEMAS[schema])
    value = model.model_validate(sample)
    dumped = value.model_dump(mode="json", by_alias=False)
    for name in fields:
        assert dumped[name] == MASK
        assert getattr(value, name).get_secret_value() not in repr(value)


def test_each_operation_has_its_own_body() -> None:
    # Bridges, fobs, link stations and alarm hubs all send `{name}`: one
    # class for all four would be named for the first, and a tool's argument
    # for a bridge would say "fob".
    bodies = {m.AlarmHubPatch, m.BridgePatch, m.FobPatch, m.LinkStationPatch}
    assert len(bodies) == 4

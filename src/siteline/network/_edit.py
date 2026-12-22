"""Read-modify-write: change some settings, and keep every other one.

A PUT replaces a resource's settings, so a body built from a fetched model
would reset the settings the model doesn't declare: models drop undeclared
fields, so that they never reach an AI tool's result. `edit()` works on the
console's own JSON instead:

1. Fetch the resource's raw JSON.
2. Drop the fields siteline knows are response-only, such as `id` and
   `metadata`, and keep the rest, including fields siteline doesn't know,
   which may be settings a newer UniFi Network added.
3. Apply the changes, given by field name (`vlan_id`) or the API's name
   (`vlanId`). A nested object is merged into the current one, unless its
   tag (`type`, `management`...) changes, which replaces it; a list or a
   plain value replaces the current one.
4. Check the result against the request body's model, and send it.

Only the raw JSON is sent; only the typed answer is returned.
"""

import types
import typing
from collections.abc import Mapping
from typing import Any, TypeAliasType, cast

from pydantic import BaseModel, SecretStr, TypeAdapter, ValidationError

MASK = "**********"

type Models = tuple[type[BaseModel], ...]


def models_in(annotation: Any) -> Models:
    """Return the models an annotation can hold, in unions, lists, aliases."""
    if isinstance(annotation, TypeAliasType):
        return models_in(annotation.__value__)
    if isinstance(annotation, type) and issubclass(annotation, BaseModel):
        return (annotation,)
    origin = typing.get_origin(annotation)
    arguments = typing.get_args(annotation)
    if origin is typing.Annotated:
        return models_in(arguments[0])
    if origin in (typing.Union, types.UnionType, list, dict):
        found: list[type[BaseModel]] = []
        for argument in arguments:
            found += [model for model in models_in(argument) if model not in found]
        return tuple(found)
    if isinstance(origin, TypeAliasType):  # a generic alias, such as `Page[T]`
        return models_in(origin.__value__)
    return ()


class _Field(typing.NamedTuple):
    alias: str
    models: Models


def _fields(models: Models) -> dict[str, _Field]:
    """Map each field's name and API name to its API name and its models."""
    fields: dict[str, _Field] = {}
    for model in models:
        if not model.__pydantic_complete__:
            # The generated models defer their annotations: until one is
            # built, its fields' aliases and types aren't known.
            model.model_rebuild()
        for name, info in model.model_fields.items():
            alias = info.alias or name
            known = fields.get(alias)
            nested = models_in(info.annotation)
            if known is not None:
                nested = known.models + tuple(item for item in nested if item not in known.models)
            fields[name] = fields[alias] = _Field(alias, nested)
    return fields


def _tags(models: Models) -> set[str]:
    """Return the API names of the fields that tell `models` apart."""
    tags: set[str] = set()
    for model in models:
        names = cast("tuple[str, ...]", getattr(model, "_tags", ()))
        tags.update(model.model_fields[name].alias or name for name in names if name in model.model_fields)
        tags.update(name for name in names if name not in model.model_fields)
    return tags


def _sendable(raw: Any, received: Models, sent: Models) -> Any:
    """Return `raw` without the fields only responses have, known or nested."""
    if isinstance(raw, list):
        return [_sendable(item, received, sent) for item in cast("list[Any]", raw)]
    if not isinstance(raw, dict) or not sent:
        return cast("Any", raw)
    known, settings = _fields(received), _fields(sent)
    body: dict[str, Any] = {}
    for key, value in cast("dict[str, Any]", raw).items():
        if key in settings:
            response = known[key].models if key in known else ()
            body[key] = _sendable(value, response, settings[key].models)
        elif key not in known:  # unknown: perhaps a newer setting, so kept
            body[key] = value
    return body


def _apply(current: Any, change: Any, models: Models, path: str) -> Any:
    """Return `current` with `change` applied, in the API's names.

    Raise `ValueError` for a name no model has, or a masked secret.
    """
    if isinstance(change, SecretStr):
        return change.get_secret_value()
    if change == MASK:
        raise ValueError(f"`{path}` is a masked secret ({MASK}): give the real value, or leave it out to keep it.")
    if isinstance(change, list):
        return [_apply(None, item, models, path) for item in cast("list[Any]", change)]
    if not isinstance(change, Mapping) or not models:
        return cast("Any", change)
    fields = _fields(models)
    named: dict[str, tuple[_Field, Any]] = {}
    for key, value in cast("Mapping[str, Any]", change).items():
        if key not in fields:
            where = f" in `{path}`" if path else ""
            raise ValueError(f"No setting named `{key}`{where}. Use the names the resource's details have.")
        named[fields[key].alias] = (fields[key], value)
    base: dict[str, Any] = dict(cast("dict[str, Any]", current)) if isinstance(current, dict) else {}
    if any(tag in named and base.get(tag) != named[tag][1] for tag in _tags(models)):
        base = {}  # another kind of object: its old settings don't apply
    for alias, (field, value) in named.items():
        base[alias] = _apply(base.get(alias), value, field.models, f"{path}.{alias}" if path else alias)
    return base


class Edit:
    """How to edit one kind of resource: its details' and its body's types."""

    def __init__(self, details: Any, body: Any) -> None:
        self.details = models_in(details)
        self.body = models_in(body)
        self.adapter: TypeAdapter[Any] = TypeAdapter(body)

    def __call__(self, raw: Mapping[str, Any], changes: Mapping[str, Any]) -> dict[str, Any]:
        """Return the body to send: `raw`'s settings with `changes` applied.

        Raise `ValueError` if a change names no setting, or if the result
        isn't a valid body; its message names each problem's place, never
        its value, which may be a passphrase.
        """
        if not changes:
            raise ValueError("No changes: name at least one setting to change.")
        body = _apply(_sendable(dict(raw), self.details, self.body), changes, self.body, "")
        try:
            self.adapter.validate_python(body)
        except ValidationError as error:
            problems = "; ".join(
                f"`{'.'.join(str(part) for part in problem['loc'])}`: {problem['msg']}"
                for problem in error.errors(include_url=False, include_input=False)
            )
            raise ValueError(f"The changed settings aren't valid: {problems}") from None
        return cast("dict[str, Any]", body)

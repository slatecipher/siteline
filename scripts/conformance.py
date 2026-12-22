# Shared: the devkit's scripts/conformance.py, copied here by devkit 0.2.0.
# Change it in clientx-devkit, then sync it; edits made here are overwritten.

"""Check a ClientX SDK against its spec, less the choices recorded on purpose.

    uv run python scripts/conformance.py [CONFIG]   # default: conformance.toml

Run it in the SDK's own environment, as it imports the SDK. It needs only
ClientX, so it runs without the devkit. It finds the endpoints through
ClientX's private registry, so a new ClientX release may need a newer copy.

It matches each endpoint of the package's sync classes to the operation with
the same method and path shape. An async twin mirrors its sync class. A prefix
every spec path shares, such as `/v1`, may be in the endpoint's path or in the
client's base URL.

What it checks, for each operation:

- It has an endpoint, and each endpoint has an operation.
- Query and header parameters, by wire name, and whether each is required.
  A paging strategy's own parameter counts as sent.
- The request body: there, required, absent.
- A response with content isn't decoded as `None`, and one without isn't
  decoded as anything else.
- A deprecated operation's endpoint warns.
- An endpoint a model can call as a tool has a docstring, as that's the
  tool's description.
- The models the endpoint sends and receives match their schemas.

A model is paired with a schema by where the endpoint uses it: its return type
with the lowest 2xx response, a page's items with the response's items, and a
`Json()` parameter that's the whole body with the request body. From there,
each field is paired by its alias, so a nested model is checked against the
schema its field holds. What's compared, and why each matters:

- **A field the schema has and the model doesn't.** Its data is dropped on
  the way in, or can't be sent on the way out.
- **A field the model has and the schema doesn't.** Fine if real answers
  have it and the spec misses it: record it with the reason.
- **Required, by direction.** A received model that requires a field the
  schema makes optional fails to decode an answer without it. A sent model
  that makes a required field optional lets a caller leave it out.
- **Enum values.** A closed `Literal` without one of the spec's values fails
  to decode it. An open one, `Literal[...] | str`, only loses its type.
- **Tagged unions.** Each tag in a discriminator's `mapping` has a variant,
  checked against its schema.

Scalar types aren't compared: `datetime`, `UUID` or a `Secret` for a string
are all choices an SDK makes on purpose. Each model is checked once per
direction, however many endpoints use it.

The config is the SDK's record of what it leaves out or does differently on
purpose, each with its reason. The check passes on a deliberate choice, so a
later session doesn't undo it:

    [[client]]
    spec = "spec/acme-shop-2.1.0.json"
    package = "acme.shop"

    [client.skip]                         # operations left out on purpose
    "tag:Reports" = "Out of scope: the SDK manages orders, not reporting."
    getOrderTagPage = "Tags are read through orders."
    "GET /v1/legacy/thing" = "Deprecated in favour of things."

    [client.accept]                       # differences kept on purpose
    "listOrders: query parameter 'filter' isn't sent" = "See filters.py."
    "model *: requires *" = "Live answers have what the models require."

    [client.envelope]                     # answers wrap the model in a key
    key = "data"
    drops = ["httpStatusCode", "traceId"] # envelope fields the SDK leaves out

A skip names an operation by `operationId`, `METHOD /path` or `tag:Name`.
An accepted difference is a line this prints, copied whole, or a pattern with
`*` that covers a kind of line. A skip or an accepted difference that no longer
matches anything is reported as stale, so the record stays true. Paths in the
config are relative to it, and the spec must be JSON. The exit code is 1 while
anything is reported.
"""

import argparse
import collections.abc
import fnmatch
import importlib
import json
import re
import sys
import tomllib
import types
import typing
from collections import defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal, TypeAliasType, Union, cast, get_args, get_origin

from clientx import AsyncClientX, AsyncResource, ClientX
from clientx._registry import _endpoints  # pyright: ignore[reportPrivateUsage]
from clientx.lazy import load_lazy_resources
from pydantic import BaseModel
from pydantic.fields import FieldInfo

type Json = dict[str, Any]

METHODS = ("get", "put", "post", "delete", "patch", "head", "options", "trace")
PLACES = {"PARAMS": "query", "HEADERS": "header", "COOKIES": "cookie"}
BODIES = {"JSON", "DATA", "FILES", "CONTENT"}
# Sent by auth=, the decoder or the body, so an endpoint needn't declare them.
IMPLIED_HEADERS = {("authorization", "header"), ("accept", "header"), ("content-type", "header")}
SEQUENCES = {
    list,
    tuple,
    set,
    frozenset,
    collections.abc.Sequence,
    collections.abc.Iterable,
    collections.abc.Iterator,
    collections.abc.AsyncIterator,
    collections.abc.AsyncIterable,
    collections.abc.Set,
}
MAPPINGS = {dict, collections.abc.Mapping}
# Keys that say nothing about a value's shape.
PROSE = {
    "description",
    "title",
    "example",
    "examples",
    "deprecated",
    "nullable",
    "externalDocs",
    "readOnly",
    "writeOnly",
}


# --- Reading the spec ---------------------------------------------------------


def as_dict(value: object) -> Json:
    """Return `value` if it's a JSON object, or else an empty one."""
    return cast("Json", value) if isinstance(value, dict) else {}


def as_list(value: object) -> list[Any]:
    """Return `value` if it's a JSON array, or else an empty one."""
    return cast("list[Any]", value) if isinstance(value, list) else []


def shape(path: str) -> str:
    """Return a path with each placeholder blanked, and no trailing slash."""
    return re.sub(r"\{[^}]+\}", "{}", path.rstrip("/") or "/")


@dataclass(frozen=True)
class Parameter:
    """A path, query, header or cookie parameter."""

    name: str
    location: str
    required: bool


@dataclass(frozen=True)
class Body:
    """A request body: each media type's schema."""

    required: bool
    content: dict[str, Json]


@dataclass(frozen=True)
class Operation:
    """One method on one path."""

    method: str
    path: str
    operation_id: str | None
    tags: list[str]
    deprecated: bool
    parameters: list[Parameter]
    body: Body | None
    responses: dict[str, Json]

    @property
    def key(self) -> tuple[str, str]:
        """The method and the path's shape, which match it to an endpoint."""
        return (self.method, shape(self.path))

    @property
    def label(self) -> str:
        """The `operationId`, or the method and path."""
        return self.operation_id or f"{self.method} {self.path}"


class Spec:
    """A spec's document, with its references followed when read."""

    def __init__(self, document: Json) -> None:
        if "swagger" in document:
            raise SystemExit("Swagger 2 specs aren't supported: convert the spec to OpenAPI 3 first.")
        self.document = document

    @classmethod
    def from_file(cls, path: Path) -> "Spec":
        """Read a spec from a JSON file; exit if it's YAML."""
        if path.suffix in {".yaml", ".yml"}:
            raise SystemExit(f"{path}: the check reads JSON specs, so save the spec as JSON.")
        return cls(as_dict(json.loads(path.read_text(encoding="utf-8"))))

    def resolve(self, value: object) -> Json:
        """Follow `$ref` within the spec until a value that isn't one.

        Raises:
            ValueError: A reference points outside the spec, or in a circle.
        """
        node = as_dict(value)
        seen: set[str] = set()
        while isinstance(ref := node.get("$ref"), str):
            if not ref.startswith("#/") or ref in seen:
                raise ValueError(f"Can't follow $ref {ref!r}")
            seen.add(ref)
            target: object = self.document
            for part in ref[2:].split("/"):
                target = as_dict(target).get(part.replace("~1", "/").replace("~0", "~"))
            node = as_dict(target)
        return node

    def operations(self) -> Iterator[Operation]:
        """Yield each operation, in the spec's order."""
        for path, item in as_dict(self.document.get("paths")).items():
            item = self.resolve(item)
            shared = [self.resolve(p) for p in as_list(item.get("parameters"))]
            for method in METHODS:
                if method not in item:
                    continue
                raw = as_dict(item[method])
                parameters = {(p.get("name"), p.get("in")): p for p in shared}
                for p in as_list(raw.get("parameters")):
                    p = self.resolve(p)
                    parameters[(p.get("name"), p.get("in"))] = p
                yield Operation(
                    method=method.upper(),
                    path=path,
                    operation_id=raw.get("operationId"),
                    tags=[str(tag) for tag in as_list(raw.get("tags"))],
                    deprecated=bool(raw.get("deprecated")),
                    parameters=[
                        Parameter(
                            str(p.get("name")), str(p.get("in")), bool(p.get("required")) or p.get("in") == "path"
                        )
                        for p in parameters.values()
                    ],
                    body=self._body(raw.get("requestBody")),
                    responses={str(code): self.resolve(r) for code, r in as_dict(raw.get("responses")).items()},
                )

    def _body(self, raw: object) -> Body | None:
        if raw is None:
            return None
        body = self.resolve(raw)
        content = {
            str(media): as_dict(as_dict(entry).get("schema")) for media, entry in as_dict(body.get("content")).items()
        }
        return Body(required=bool(body.get("required")), content=content)

    def common_prefix(self) -> str:
        """Return the segments every path starts with, up to a placeholder."""
        paths = [operation.path.strip("/").split("/") for operation in self.operations()]
        shared: list[str] = []
        for parts in zip(*paths, strict=False):
            if len(set(parts)) != 1 or parts[0].startswith("{"):
                break
            shared.append(parts[0])
        return "/" + "/".join(shared) if shared else ""


def json_media_type(content: dict[str, Json]) -> str | None:
    """Return the first JSON media type of a body's or response's content."""
    for media in content:
        base = media.split(";")[0].strip()
        if base == "application/json" or base.endswith("+json"):
            return media
    return None


def success_responses(operation: Operation) -> dict[str, Json]:
    """Return the 2xx responses, lowest first; a `2XX` range counts too."""
    return {code: operation.responses[code] for code in sorted(c for c in operation.responses if c.startswith("2"))}


# --- Reading the record -------------------------------------------------------


@dataclass
class Client:
    """One `[[client]]` table: an SDK package, its spec, and its choices."""

    spec: Path
    package: str
    skip: dict[str, str] = field(default_factory=dict[str, str])
    accept: dict[str, str] = field(default_factory=dict[str, str])
    envelope_key: str | None = None
    envelope_drops: frozenset[str] = frozenset()


def read_config(path: Path) -> list[Client]:
    """Return the config's clients; exit if a table has an unknown key."""
    with path.open("rb") as file:
        document = tomllib.load(file)
    clients: list[Client] = []
    for table in document.get("client", []):
        unknown = set(table) - {"spec", "package", "skip", "accept", "envelope"}
        if unknown:
            raise SystemExit(f"{path}: unknown keys {sorted(unknown)}")
        envelope = table.get("envelope", {})
        clients.append(
            Client(
                spec=(path.parent / table["spec"]).resolve(),
                package=table["package"],
                skip=dict(table.get("skip", {})),
                accept=dict(table.get("accept", {})),
                envelope_key=envelope.get("key"),
                envelope_drops=frozenset(envelope.get("drops", [])),
            )
        )
    return clients


@dataclass
class Findings:
    """What's reported for one client, less what its record accepts."""

    client: Client
    lines: list[str] = field(default_factory=list[str])
    used_skips: set[str] = field(default_factory=set[str])
    used_accepts: set[str] = field(default_factory=set[str])

    def report(self, line: str) -> None:
        """Add a line, unless the record accepts it."""
        accepted = [key for key in self.client.accept if key == line or ("*" in key and fnmatch.fnmatchcase(line, key))]
        if accepted:
            self.used_accepts.update(accepted)
        else:
            self.lines.append(line)

    def is_skipped(self, operation: Operation) -> bool:
        """Return whether the record skips the operation."""
        keys = [operation.operation_id, f"{operation.method} {operation.path}", *(f"tag:{t}" for t in operation.tags)]
        for key in keys:
            if key is not None and key in self.client.skip:
                self.used_skips.add(key)
                return True
        return False

    def stale(self) -> list[str]:
        """Return a line for each skip or accepted difference nothing used."""
        return [
            f"stale skip {key!r}: no operation matches it" for key in sorted(self.client.skip.keys() - self.used_skips)
        ] + [
            f"stale accept {key!r}: it no longer occurs"
            for key in sorted(self.client.accept.keys() - self.used_accepts)
        ]


# --- Checking endpoints -------------------------------------------------------


def sync_endpoints(package: str) -> list[Any]:
    """Return each endpoint the package's sync clients and resources declare."""
    module = importlib.import_module(package)
    for name in getattr(module, "__all__", dir(module)):
        value = getattr(module, name, None)
        if isinstance(value, type) and issubclass(value, ClientX | AsyncClientX):
            load_lazy_resources(value)  # So lazily mounted resources register.
    found: list[Any] = []
    for _, endpoint in list(_endpoints.values()):
        owner = endpoint.owner
        if owner is None or not (owner.__module__ == package or owner.__module__.startswith(package + ".")):
            continue
        if issubclass(owner, AsyncResource | AsyncClientX):
            continue
        found.append(endpoint)
    return found


def compare(operation: Operation, endpoint: Any) -> list[str]:
    """Return how an endpoint differs from its operation, one line each."""
    problems = _parameter_problems(operation, endpoint)
    problems += _body_problems(operation, endpoint)
    problems += _response_problems(operation, endpoint)
    if operation.deprecated and not endpoint.deprecated:
        problems.append("is deprecated in the spec: pass deprecated= on the verb")
    # list_tools leaves out private names, such as a read-modify-write
    # helper's `_get_raw`, and endpoints with include_in_tools=False.
    is_tool = endpoint.include_in_tools and not endpoint.signature.name.startswith("_")
    if is_tool and not (endpoint.signature.doc or "").strip():
        problems.append("has no docstring, which is its tool's description")
    return problems


def _wire_key(name: str, place: str) -> tuple[str, str]:
    """Return a parameter's name and place; a header's name in lowercase."""
    return (name.lower() if place == "header" else name, place)


def _sent_parameters(endpoint: Any) -> dict[tuple[str, str], bool]:
    """Return each parameter the endpoint sends, and whether it's required."""
    fields: dict[str, Any] = endpoint.request_model.model_fields if endpoint.request_model else {}
    sent: dict[tuple[str, str], bool] = {}
    for route in endpoint.request_routes or ():
        place = PLACES.get(route.argument.name)
        if place is None:
            continue
        if route.spread_keys:
            for _, key in route.spread_keys:
                sent[(key, place)] = False
        else:
            sent[(route.key, place)] = fields[route.name].is_required()
    paging = getattr(endpoint.paginate, "param", None)
    if paging:
        sent.setdefault((paging, "query"), False)
    return sent


def _parameter_problems(operation: Operation, endpoint: Any) -> list[str]:
    sent = _sent_parameters(endpoint)
    sent_keys = {_wire_key(name, place): required for (name, place), required in sent.items()}
    problems: list[str] = []
    for parameter in operation.parameters:
        key = _wire_key(parameter.name, parameter.location)
        if parameter.location == "path" or (key in IMPLIED_HEADERS and key not in sent_keys):
            continue
        if key not in sent_keys:
            required = " (required)" if parameter.required else ""
            problems.append(f"{parameter.location} parameter {parameter.name!r} isn't sent{required}")
        elif parameter.required != sent_keys[key]:
            spec_says = "required" if parameter.required else "optional"
            problems.append(f"{parameter.location} parameter {parameter.name!r} is {spec_says} in the spec")
    spec_keys = {_wire_key(p.name, p.location) for p in operation.parameters}
    problems += [
        f"sends {place} parameter {name!r}, which the spec doesn't have"
        for name, place in sent
        if _wire_key(name, place) not in spec_keys
    ]
    return problems


def _body_problems(operation: Operation, endpoint: Any) -> list[str]:
    has_body = any(route.argument.name in BODIES for route in endpoint.request_routes or ())
    if operation.body and not has_body:
        return ["doesn't send the request body" + (" (required)" if operation.body.required else "")]
    if has_body and not operation.body:
        return ["sends a body the spec doesn't have"]
    return []


def _response_problems(operation: Operation, endpoint: Any) -> list[str]:
    if endpoint.paginate is not None or endpoint.stream_response:
        return []
    responses = success_responses(operation)
    has_content = any(response.get("content") for response in responses.values())
    annotation = endpoint.signature.returns.annotation
    if has_content and _returns_none(annotation):
        return [f"returns None, but the spec's {next(iter(responses))} has content"]
    if responses and not has_content and not _returns_none(annotation) and not _is_response(annotation):
        return [f"decodes {getattr(annotation, '__name__', annotation)}, but the spec's success has no content"]
    return []


def _returns_none(annotation: Any) -> bool:
    return annotation is None or annotation is type(None)


def _is_response(annotation: Any) -> bool:
    """Return whether it returns the raw response, or may return None."""
    if getattr(annotation, "__name__", "") == "Response":
        return True
    if get_origin(annotation) in (Union, types.UnionType):
        return any(_returns_none(arm) or _is_response(arm) for arm in get_args(annotation))
    return False


# --- Checking models ----------------------------------------------------------


@dataclass
class ModelCheck:
    """The model problems found so far, each once, and the pairs checked."""

    spec: Spec
    envelope_key: str | None = None
    envelope_drops: frozenset[str] = frozenset()
    problems: list[str] = field(default_factory=list[str])
    seen: set[tuple[Any, ...]] = field(default_factory=set[tuple[Any, ...]])
    reported: set[tuple[Any, ...]] = field(default_factory=set[tuple[Any, ...]])

    def report(self, line: str, key: tuple[Any, ...] | None = None) -> None:
        """Add a problem once: by `key` if given, such as a model and field."""
        key = key or (line,)
        if key not in self.reported:
            self.reported.add(key)
            self.problems.append(line)

    def endpoint(self, operation: Operation, endpoint: Any) -> None:
        """Check the models an endpoint receives and sends."""
        responses = success_responses(operation)
        if responses and not endpoint.stream_response:
            code, response = next(iter(responses.items()))
            content: Json = response.get("content", {})
            media = json_media_type(content)
            if media is not None:
                schema = content[media].get("schema", {})
                annotation = endpoint.signature.returns.annotation
                if endpoint.paginate is not None:
                    annotation = _element(annotation)
                    schema = self._page_items(schema, getattr(endpoint.paginate, "items", None))
                elif self.envelope_key:
                    schema = self._unwrap_envelope(annotation, schema)
                if schema is not None:
                    self.compare(annotation, schema, received=True, where=f"{operation.label} {code}")
        body = operation.body
        media = json_media_type(body.content) if body else None
        if body is not None and media is not None:
            annotation = _whole_json_body(endpoint)
            if annotation is not None:
                self.compare(annotation, body.content[media], received=False, where=f"{operation.label} body")

    def _unwrap_envelope(self, annotation: Any, schema: Json) -> Json:
        """Return the part of an enveloped answer the endpoint's model is for.

        A model that keeps the envelope, such as a page holding `data` and a
        next token, is compared with the envelope, less the fields the SDK
        drops on purpose. Any other model is compared with what `data` holds.
        """
        properties, required = self._flatten(schema)
        if self.envelope_key not in properties:
            return schema
        model = _unwrap(annotation)
        keeps = (
            isinstance(model, type)
            and issubclass(model, BaseModel)
            and any(_wire_name(name, info) == self.envelope_key for name, info in _fields(model).items())
        )
        if not keeps:
            return properties[self.envelope_key]
        kept = {name: value for name, value in properties.items() if name not in self.envelope_drops}
        return {"type": "object", "properties": kept, "required": sorted(required & kept.keys())}

    def _page_items(self, schema: Json, items_key: str | None) -> Json | None:
        if items_key:
            prop = self._flatten(schema)[0].get(items_key)
            return self.spec.resolve(prop).get("items") if prop else None
        return self.spec.resolve(schema).get("items")

    def compare(self, annotation: Any, schema: Any, *, received: bool, where: str, tag: str | None = None) -> None:
        """Compare an annotation with a schema, and a model field by field."""
        annotation = _unwrap(annotation)
        ref = as_dict(schema).get("$ref")
        resolved = self.spec.resolve(schema)
        if _is_untyped(resolved):
            return  # `{}`, or a description alone, holds any value.
        arms = _union_arms(annotation)
        origin, args = get_origin(annotation), get_args(annotation)
        if len(arms) > 1:
            self._union(arms, resolved, received=received, where=where)
        elif isinstance(annotation, type) and issubclass(annotation, BaseModel):
            # A model for a union has its own validator, which decides.
            if not {"discriminator", "oneOf", "anyOf"} & resolved.keys():
                self._model(annotation, resolved, ref, received=received, where=where, tag=tag)
        elif origin in SEQUENCES and resolved.get("type") == "array":
            if args:
                self.compare(args[0], resolved.get("items", {}), received=received, where=where)
        elif origin in MAPPINGS and isinstance(resolved.get("additionalProperties"), dict):
            if len(args) == 2:
                self.compare(args[1], resolved["additionalProperties"], received=received, where=where)
        elif "enum" in resolved:
            self._enum(annotation, resolved, ref, where=where)

    def _model(
        self,
        model: type[BaseModel],
        schema: Json,
        ref: str | None,
        *,
        received: bool,
        where: str,
        tag: str | None = None,
    ) -> None:
        key = (model, ref or id(schema), received)
        if key in self.seen:
            return
        self.seen.add(key)
        name = model.__name__
        against = f"schema {ref.rsplit('/', 1)[-1]}" if ref else where
        properties, required = self._flatten(schema)
        fields = {_wire_name(field_name, info): info for field_name, info in _fields(model).items()}
        for prop in properties:
            if prop not in fields:
                self.report(f"model {name}: lacks field {prop!r} of {against}", (name, "lacks", prop))
        is_map = properties == {} and schema.get("additionalProperties") not in (None, False)
        for wire, info in fields.items():
            if wire not in properties:
                if not is_map:
                    self.report(f"model {name}: has field {wire!r}, which {against} doesn't", (name, "has", wire))
                continue
            self._required(name, wire, info, received=received, in_schema=wire in required, against=against)
            if wire != tag:  # The discriminator's mapping decides a variant's tag.
                self.compare(info.annotation, properties[wire], received=received, where=f"{against}.{wire}")

    def _required(
        self, name: str, wire: str, info: FieldInfo, *, received: bool, in_schema: bool, against: str
    ) -> None:
        """Report a field whose required-ness breaks its direction."""
        if received and info.is_required() and not in_schema:
            self.report(f"model {name}: requires {wire!r}, which {against} makes optional", (name, "requires", wire))
        # A default, such as a tag's `type: Literal["IPV4"] = "IPV4"`,
        # still sends a value; only `None` lets the caller leave it out.
        if not received and not info.is_required() and info.default is None and in_schema:
            self.report(f"model {name}: makes {wire!r} optional, which {against} requires", (name, "optional", wire))

    def _union(self, arms: list[Any], schema: Json, *, received: bool, where: str) -> None:
        discriminator = schema.get("discriminator")
        models = [arm for arm in arms if isinstance(arm, type) and issubclass(arm, BaseModel)]
        if not discriminator or not models:
            nullable = [arm for arm in arms if arm is not type(None)]
            if len(nullable) == 1:  # `X | None`
                self.compare(nullable[0], schema, received=received, where=where)
            return
        tag_name: str = discriminator.get("propertyName", "")
        mapping: dict[str, str] = discriminator.get("mapping", {})
        for tag, target in mapping.items():
            variant = next((m for m in models if tag in _tag_values(m, tag_name)), None)
            if variant is None:
                self.report(f"{where}: no variant for tag {tag!r} of {target.rsplit('/', 1)[-1]}")
                continue
            self.compare(variant, {"$ref": target}, received=received, where=where, tag=tag_name)

    def _enum(self, annotation: Any, schema: Json, ref: str | None, *, where: str) -> None:
        values, is_open = _literal_values(annotation)
        if values is None:
            return
        against = f"schema {ref.rsplit('/', 1)[-1]}" if ref else where
        missing = [v for v in schema["enum"] if v is not None and v not in values]
        extra = [v for v in values if v not in schema["enum"]]
        if missing and not is_open:
            self.report(f"{against}: the Literal lacks {', '.join(map(repr, missing))}, so decoding it fails")
        if extra:
            self.report(f"{against}: the Literal has {', '.join(map(repr, extra))}, which the spec doesn't")

    def _flatten(self, schema: object) -> tuple[Json, set[str]]:
        """Return a schema's properties and required names, `allOf` merged."""
        schema = self.spec.resolve(schema)
        properties: Json = {}
        required: set[str] = set()
        for arm in as_list(schema.get("allOf")):
            arm_properties, arm_required = self._flatten(arm)
            for name, value in arm_properties.items():
                # A later arm's typed property wins over a base's untyped `{}`.
                if name not in properties or value:
                    properties[name] = value
            required |= arm_required
        properties.update(as_dict(schema.get("properties")))
        required |= {str(name) for name in as_list(schema.get("required"))}
        return properties, required


def _unwrap(annotation: Any) -> Any:
    """Return an annotation without `Annotated` and `type` aliases."""
    while True:
        origin = get_origin(annotation)
        if isinstance(annotation, TypeAliasType):
            annotation = annotation.__value__
        elif origin is typing.Annotated:
            annotation = get_args(annotation)[0]
        elif isinstance(origin, TypeAliasType):  # A generic alias, `Page[Device]`.
            annotation = origin.__value__
        else:
            return annotation


def _union_arms(annotation: Any) -> list[Any]:
    if get_origin(annotation) in (Union, types.UnionType):
        return [_unwrap(arm) for arm in get_args(annotation)]
    return [annotation]


def _element(annotation: Any) -> Any:
    """Return what a paging endpoint yields: `T` of `Iterator[T]`, or as is."""
    annotation = _unwrap(annotation)
    if get_origin(annotation) in SEQUENCES and get_args(annotation):
        return get_args(annotation)[0]
    return annotation


def _whole_json_body(endpoint: Any) -> Any | None:
    """Return the annotation of the one `Json()` parameter that is the body."""
    routes = [route for route in endpoint.request_routes or () if route.argument.name == "JSON"]
    if len(routes) != 1 or routes[0].send.embed:
        return None
    return endpoint.request_model.model_fields[routes[0].name].annotation


def _is_untyped(schema: Json) -> bool:
    return all(key in PROSE or key.startswith("x-") for key in schema)


def _fields(model: type[BaseModel]) -> dict[str, FieldInfo]:
    """Return a model's fields, rebuilding it first if it's incomplete.

    A model whose module defers its annotations, as a lazily loaded models
    module does, gets each `Field(alias=...)` from `Annotated` only when it's
    rebuilt, which Pydantic otherwise does on first use.
    """
    if not model.__pydantic_complete__:
        model.model_rebuild()
    return model.model_fields


def _wire_name(name: str, info: FieldInfo) -> str:
    alias = info.validation_alias if isinstance(info.validation_alias, str) else info.alias
    return alias or name


def _tag_values(model: type[BaseModel], tag_name: str) -> list[Any]:
    for field_name, info in _fields(model).items():
        if _wire_name(field_name, info) == tag_name:
            values, _ = _literal_values(info.annotation)
            return values or []
    return []


def _literal_values(annotation: Any) -> tuple[list[Any] | None, bool]:
    """Return a `Literal`'s values, and if it's open: `Literal[...] | str`."""
    values: list[Any] = []
    is_open = False
    found = False
    for arm in _union_arms(_unwrap(annotation)):
        if get_origin(arm) is Literal:
            values.extend(get_args(arm))
            found = True
        elif arm in (str, int, float):
            is_open = True
    return (values if found else None), is_open


# --- Running ------------------------------------------------------------------


def check(client: Client) -> tuple[list[str], int, int]:
    """Return one client's lines, and its operation and endpoint counts."""
    spec = Spec.from_file(client.spec)
    operations = list(spec.operations())
    endpoints = sync_endpoints(client.package)
    findings = Findings(client)
    models = ModelCheck(spec, client.envelope_key, client.envelope_drops)
    matched = _match(spec, endpoints, findings)
    for operation in operations:
        _check_operation(operation, matched.get(operation.label, []), findings, models)
    for problem in models.problems:
        findings.report(problem)
    return findings.lines + findings.stale(), len(operations), len(endpoints)


def _match(spec: Spec, endpoints: list[Any], findings: Findings) -> dict[str, list[Any]]:
    """Return each operation's endpoints by label; report the unmatched ones."""
    prefix = spec.common_prefix()
    by_key: dict[tuple[str, str], Operation] = {}
    for operation in spec.operations():
        by_key[operation.key] = operation
        if prefix:
            by_key.setdefault((operation.method, shape(operation.path.removeprefix(prefix) or "/")), operation)
    matched: defaultdict[str, list[Any]] = defaultdict(list)
    for endpoint in endpoints:
        operation = by_key.get((str(endpoint.method), shape(endpoint.raw_path)))
        if operation is None:
            path = f"{endpoint.method} {endpoint.raw_path}"
            findings.report(f"{endpoint.signature.qualname}: {path} has no operation in the spec")
        else:
            matched[operation.label].append(endpoint)
    return matched


def _check_operation(operation: Operation, found: list[Any], findings: Findings, models: ModelCheck) -> None:
    if findings.is_skipped(operation):
        if found:
            names = ", ".join(endpoint.signature.qualname for endpoint in found)
            findings.report(f"{operation.label}: is skipped in the config, but {names} implements it")
        return
    if not found:
        findings.report(f"{operation.label}: {operation.method} {operation.path} has no endpoint")
        return
    seen: set[str] = set()
    for endpoint in found:
        for problem in compare(operation, endpoint):
            if problem not in seen:
                seen.add(problem)
                findings.report(f"{operation.label}: {problem}")
        models.endpoint(operation, endpoint)


def main() -> int:
    """Check each client in the config, and return the exit code."""
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("config", nargs="?", default="conformance.toml", type=Path)
    arguments = parser.parse_args()
    sys.path.insert(0, str(Path.cwd()))
    failed = False
    for client in read_config(arguments.config.resolve()):
        lines, operations, endpoints = check(client)
        print(
            f"{client.package} against {client.spec.name}: {operations} operations, {endpoints} sync endpoints, "
            f"{len(client.skip)} skips, {len(client.accept)} accepted differences: {len(lines)} reported"
        )
        for line in lines:
            print(f"  {line}")
        failed = failed or bool(lines)
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())

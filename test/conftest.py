import json
import socket
import ssl
import threading
import tomllib
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

import httpx2
import pytest

ROOT = Path(__file__).resolve().parent.parent
SPEC = ROOT / "spec" / "network.json"
SAMPLES = Path(__file__).resolve().parent / "fixtures" / "live"
SITE = "6a2f4d1e-0000-4000-8000-000000000001"


def pytest_configure() -> None:
    """Raise `pytest.UsageError` if a spec the tests read isn't downloaded."""
    listed = tomllib.loads((ROOT / "spec" / "specs.toml").read_text())
    missing = [name for name in listed if not (ROOT / "spec" / name).exists()]
    if missing:
        raise pytest.UsageError(f"Run `make specs` first, to download {', '.join(missing)}.")


@pytest.fixture
def anyio_backend() -> str:
    # asyncio only: anyio 4.10, the lowest allowed, would try trio too.
    return "asyncio"


@pytest.fixture(autouse=True, scope="session")
def _away_from_the_real_config(tmp_path_factory: pytest.TempPathFactory) -> Iterator[None]:
    """Point `XDG_CONFIG_HOME` at an empty folder, and unset the variables.

    So no test reads the real saved consoles, or a real console's address
    or key.
    """
    with pytest.MonkeyPatch.context() as patch:
        patch.setenv("XDG_CONFIG_HOME", str(tmp_path_factory.mktemp("no-saved-consoles")))
        for name in (
            "SITELINE_CONFIG_DIR",
            "UNIFI_HOST",
            "UNIFI_PORT",
            "UNIFI_KEY_PIN",
            "UNIFI_CLOUD_ID",
            "UNIFI_API_KEY",
            "UNIFI_SITE_MANAGER_KEY",
        ):
            patch.delenv(name, raising=False)
        yield


@pytest.fixture
def sent() -> list[httpx2.Request]:
    """The requests `serve`'s and `route`'s transports got."""
    return []


@pytest.fixture
def serve(sent: list[httpx2.Request]) -> Callable[..., httpx2.MockTransport]:
    """Make transports that answer every request with one body.

    `serve(body, status=200)` answers with `body` as JSON (no body for
    `None`), or `body` itself if it's an `httpx2.Response`, and records each
    request in `sent`. Test modules name the type:
    `type Serve = Callable[..., MockTransport]`.
    """

    def transport(body: object, status: int = 200) -> httpx2.MockTransport:
        def handler(request: httpx2.Request) -> httpx2.Response:
            sent.append(request)
            if isinstance(body, httpx2.Response):
                return body
            return httpx2.Response(status) if body is None else httpx2.Response(status, json=body)

        return httpx2.MockTransport(handler)

    return transport


@pytest.fixture
def route(sent: list[httpx2.Request]) -> Callable[[Mapping[str, object]], httpx2.MockTransport]:
    """Make transports that answer each request by its path's end.

    `route({"/devices": body, ...})` answers a request whose path ends with
    a key with that body, and records it in `sent`.
    """

    def transport(bodies: Mapping[str, object]) -> httpx2.MockTransport:
        def handler(request: httpx2.Request) -> httpx2.Response:
            sent.append(request)
            for end, body in bodies.items():
                if request.url.path.endswith(end):
                    return httpx2.Response(200, json=body)
            raise AssertionError(f"No body for {request.url.path}")

        return httpx2.MockTransport(handler)

    return transport


@pytest.fixture(scope="session")
def spec() -> dict[str, Any]:
    """UniFi Network's OpenAPI spec, which siteline is built from."""
    return json.loads(SPEC.read_text())


@pytest.fixture(scope="session")
def example(spec: dict[str, Any]) -> Callable[[Mapping[str, Any]], Any]:
    """Make the smallest valid value of a spec schema: its required fields.

    A discriminated union gives its first variant, tagged.
    """
    schemas: dict[str, Any] = spec["components"]["schemas"]

    # A variant's own tag, from the union that maps to it: (field, tag).
    tags: dict[str, tuple[str, str]] = {}
    for schema in schemas.values():
        if "discriminator" in schema:
            for tag, ref in schema["discriminator"]["mapping"].items():
                tags.setdefault(ref.rsplit("/", 1)[-1], (schema["discriminator"]["propertyName"], tag))

    def resolve(schema: Mapping[str, Any]) -> Mapping[str, Any]:
        while "$ref" in schema:
            schema = schemas[schema["$ref"].rsplit("/", 1)[-1]]
        return schema

    def make(schema: Mapping[str, Any], seen: frozenset[str] = frozenset()) -> Any:
        if "$ref" in schema:
            name = schema["$ref"].rsplit("/", 1)[-1]
            target = schemas[name]
            if "discriminator" in target and name not in seen:
                tag, ref = next(iter(target["discriminator"]["mapping"].items()))
                value = make({"$ref": ref}, seen | {name})
                value[target["discriminator"]["propertyName"]] = tag
                return value
            value = make(target, seen | {name})
            if name in tags and isinstance(value, dict):
                value[tags[name][0]] = tags[name][1]
            return value
        if "allOf" in schema:
            merged: dict[str, Any] = {}
            for part in schema["allOf"]:
                # A base, not one of its variants.
                part_value = make(resolve(part), seen)
                if isinstance(part_value, dict):
                    merged.update(part_value)  # pyright: ignore[reportUnknownArgumentType]
            required = schema.get("required", [])
            for name, prop in schema.get("properties", {}).items():
                if name in required:
                    merged[name] = make(prop, seen)
            for name in required:
                if name in schema.get("properties", {}):
                    continue
                for part in reversed(schema["allOf"]):  # the later, narrower, first
                    properties = resolve(part).get("properties", {})
                    if name in properties:
                        merged[name] = make(properties[name], seen)
                        break
            return merged
        for key in ("oneOf", "anyOf"):
            if key in schema:
                return make(schema[key][0], seen)
        if "enum" in schema:
            return schema["enum"][0]
        kind = schema.get("type")
        if isinstance(kind, list):
            kind = next(k for k in kind if k != "null")  # pyright: ignore[reportUnknownVariableType]
        if kind == "object" or "properties" in schema:
            props = schema.get("properties", {})
            return {name: make(props[name], seen) for name in schema.get("required", []) if name in props}
        if kind == "array":
            return [make(schema["items"], seen)] if schema.get("minItems") else []
        if kind == "integer":
            return int(schema.get("minimum", 1))
        if kind == "number":
            return float(schema.get("minimum", 1))
        if kind == "boolean":
            return True
        formats = {"uuid": SITE, "date-time": "2026-01-02T03:04:05Z", "date": "2026-01-02"}
        return formats.get(schema.get("format", ""), "text")

    return make


PROTECT_SPEC = Path(__file__).resolve().parent.parent / "spec" / "protect.json"


@pytest.fixture(scope="session")
def protect_spec() -> dict[str, Any]:
    """UniFi Protect's OpenAPI spec."""
    return json.loads(PROTECT_SPEC.read_text())


@pytest.fixture(scope="session")
def protect_example(protect_spec: dict[str, Any]) -> Callable[[dict[str, Any]], Any]:
    """Make a value a Protect schema allows: its example, or one of its type.

    Every field is given, from the field's first `examples` entry or its
    type, as Protect has no live samples to test with.
    """
    schemas: dict[str, Any] = protect_spec["components"]["schemas"]

    def resolve(schema: dict[str, Any]) -> dict[str, Any]:
        """Return the schema a `$ref` names, or the schema itself."""
        ref = schema.get("$ref")
        return resolve(schemas[ref.rsplit("/", 1)[-1]]) if ref else schema

    def example(schema: dict[str, Any]) -> Any:  # noqa: C901, PLR0911 - one branch per kind of schema
        """Return a value the schema allows."""
        own = schema.get("examples")
        schema = resolve(schema)
        own = own or schema.get("examples")
        if own and not isinstance(own[0], dict):
            return own[0]
        if "const" in schema:
            return schema["const"]
        if "enum" in schema:
            return schema["enum"][0]
        parts = [resolve(part) for part in schema.get("oneOf") or schema.get("anyOf") or []]
        if parts:
            return example(next(part for part in parts if part.get("type") != "null"))
        if "allOf" in schema:
            values = [example(part) for part in schema["allOf"]]
            if not all(isinstance(value, dict) for value in values):  # a primitive, narrowed
                return max(values[0], schema.get("minimum", values[0]))
            merged: dict[str, Any] = {}
            for value in values:
                merged.update(value)
            return merged
        kind = schema.get("type")
        if isinstance(kind, list):
            kind = next(k for k in cast("list[str]", kind) if k != "null")
        if kind == "object" or "properties" in schema:
            return {key: example(value) for key, value in schema.get("properties", {}).items()}
        if kind == "array":
            return [example(schema.get("items", {}))]
        if kind == "string":
            return {"date-time": "2026-12-21T10:00:00Z", "uri": "rtsps://192.0.2.1:7441/stream"}.get(
                schema.get("format", ""), "text"
            )
        if kind in {"integer", "number"}:
            return schema.get("minimum", 1)
        if kind == "boolean":
            return True
        return None

    return example


DATA = Path(__file__).resolve().parent / "data"
INFO = b'{"applicationVersion": "10.0.0"}'
RESPONSE = b"HTTP/1.1 200 OK\r\nContent-Type: application/json\r\nContent-Length: %d\r\nConnection: close\r\n\r\n%s"


@dataclass
class Server:
    """A TLS server's port, and the bytes each connection sent it."""

    port: int
    received: list[bytes] = field(default_factory=list[bytes])
    done: threading.Condition = field(default_factory=threading.Condition)

    def record(self, data: bytes) -> None:
        with self.done:
            self.received.append(data)
            self.done.notify_all()

    def connections(self, count: int = 1) -> list[bytes]:
        """Wait for `count` connections to end, and return what each sent."""
        with self.done:
            assert self.done.wait_for(lambda: len(self.received) >= count, timeout=5)
            return list(self.received)


def _serve(listener: socket.socket, context: ssl.SSLContext, server: Server, stop: threading.Event) -> None:
    while not stop.is_set():
        try:
            raw, _ = listener.accept()
        except TimeoutError:
            continue
        except OSError:
            return
        with raw:
            raw.settimeout(5)
            try:
                tls = context.wrap_socket(raw, server_side=True)
            except (ssl.SSLError, OSError):
                server.record(b"")
                continue
            data = b""
            try:
                while b"\r\n\r\n" not in data:
                    chunk = tls.recv(65536)
                    if not chunk:
                        break
                    data += chunk
                if data:
                    tls.sendall(RESPONSE % (len(INFO), INFO))
            except (ssl.SSLError, OSError):
                pass
            server.record(data)
            try:
                tls.close()
            except OSError:
                pass


@pytest.fixture
def tls_server() -> Iterator[Callable[[str, str], Server]]:
    """Start TLS servers: `tls_server("console.pem", "console.key")`."""
    stops: list[tuple[threading.Event, threading.Thread, socket.socket]] = []

    def start(certificate: str, key: str) -> Server:
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(DATA / certificate, DATA / key)
        listener = socket.create_server(("127.0.0.1", 0))
        listener.settimeout(0.1)
        server = Server(listener.getsockname()[1])
        stop = threading.Event()
        thread = threading.Thread(target=_serve, args=(listener, context, server, stop), daemon=True)
        thread.start()
        stops.append((stop, thread, listener))
        return server

    yield start
    for stop, thread, listener in stops:
        stop.set()
        thread.join(5)
        listener.close()

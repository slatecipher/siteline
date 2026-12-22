"""The clients: constructors, paging, finding sites, auth and errors."""

import json
import subprocess
import sys
from collections.abc import Callable, Generator
from pathlib import Path
from typing import Any

import httpx2
import pytest
from clientx import ClientX, StatusError
from clientx.lazy import load_lazy_resources

from siteline import ApiKey, AsyncUniFiNetwork, UniFiNetwork
from siteline._console import ConsoleApp
from siteline.network import api_error
from siteline.network.models import ApiError, ConnectorError, ConsoleError

SAMPLES = Path(__file__).resolve().parent / "fixtures" / "live"
SITE = json.loads((SAMPLES / "sites.json").read_text())["data"][0]
DEVICES = json.loads((SAMPLES / "s_devices.json").read_text())["data"]
SITE_ID = SITE["id"]

type Serve = Callable[..., httpx2.MockTransport]


def pages(items: list[Any], sent: list[httpx2.Request]) -> httpx2.MockTransport:
    """A transport that pages `items` as the console does."""

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        offset = int(request.url.params.get("offset", 0))
        limit = int(request.url.params.get("limit", 25))
        data = items[offset : offset + limit]
        page = {"offset": offset, "limit": limit, "count": len(data), "totalCount": len(items), "data": data}
        return httpx2.Response(200, json=page)

    return httpx2.MockTransport(handler)


def test_local_builds_the_url(serve: Serve, sent: list[httpx2.Request]) -> None:
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve({"applicationVersion": "1"})) as api:
        api.info.get()
    assert str(sent[0].url) == "https://192.0.2.1/proxy/network/integration/v1/info"
    assert sent[0].headers["User-Agent"].startswith("siteline/")


@pytest.mark.parametrize(
    ("host", "port", "url"),
    [
        ("unifi.lan", 8443, "https://unifi.lan:8443/proxy/network/integration/v1/info"),
        ("[2001:db8::1]", None, "https://[2001:db8::1]/proxy/network/integration/v1/info"),
        ("2001:db8::1", None, "https://[2001:db8::1]/proxy/network/integration/v1/info"),
    ],
)
def test_local_hosts(host: str, port: int | None, url: str, serve: Serve, sent: list[httpx2.Request]) -> None:
    transport = serve({"applicationVersion": "1"})
    with UniFiNetwork.local(host, port=port, auth=ApiKey("key"), transport=transport) as api:
        api.info.get()
    assert str(sent[0].url) == url


@pytest.mark.parametrize("host", ["", "https://192.0.2.1", "192.0.2.1/x", "192.0.2.1:443", "me@192.0.2.1"])
def test_local_refuses_more_than_a_host(host: str) -> None:
    with pytest.raises(ValueError, match="address alone"):
        UniFiNetwork.local(host, auth=ApiKey("key"))


def test_cloud_builds_the_url(serve: Serve, sent: list[httpx2.Request]) -> None:
    transport = serve({"applicationVersion": "1"})
    with UniFiNetwork.cloud("942A6FF6:123", auth=ApiKey("key"), transport=transport) as api:
        api.info.get()
    assert str(sent[0].url) == (
        "https://api.ui.com/v1/connector/consoles/942A6FF6:123/proxy/network/integration/v1/info"
    )


class OtherApp(ConsoleApp[httpx2.BaseTransport], ClientX):
    _app = "protect"


def test_each_app_has_its_own_path() -> None:
    with OtherApp.local("192.0.2.1", auth=ApiKey("key")) as api:
        assert str(api.base_url) == "https://192.0.2.1/proxy/protect/integration/v1/"
    with OtherApp.cloud("942A6FF6:123", auth=ApiKey("key")) as api:
        assert (
            str(api.base_url) == "https://api.ui.com/v1/connector/consoles/942A6FF6:123/proxy/protect/integration/v1/"
        )


@pytest.mark.parametrize("console_id", ["", "a/b"])
def test_cloud_refuses_bad_ids(console_id: str) -> None:
    with pytest.raises(ValueError, match="Not a console ID"):
        UniFiNetwork.cloud(console_id, auth=ApiKey("key"))


def test_cloud_sends_a_429_again(sent: list[httpx2.Request]) -> None:
    answers = [
        httpx2.Response(429, headers={"Retry-After": "0"}, json={"code": "RATE", "httpStatusCode": 429,
                                                                  "message": "slow", "traceId": "t"}),
        httpx2.Response(200, json={"applicationVersion": "1"}),
    ]  # fmt: skip

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        return answers[len(sent) - 1]

    with UniFiNetwork.cloud("c", auth=ApiKey("key"), transport=httpx2.MockTransport(handler)) as api:
        assert api.info.get().application_version == "1"
    assert len(sent) == 2


def test_the_key_is_hidden() -> None:
    assert repr(ApiKey("secret")) == "ApiKey('********')"


@pytest.mark.parametrize("key", ["", "   ", "\n"])
def test_an_empty_key_is_refused(key: str) -> None:
    with pytest.raises(ValueError, match="empty"):
        ApiKey(key)


def test_a_trailing_newline_is_stripped(serve: Serve, sent: list[httpx2.Request]) -> None:
    transport = serve({"applicationVersion": "1"})
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("abc123\n"), transport=transport) as api:
        api.info.get()
    assert sent[0].headers["X-API-KEY"] == "abc123"


@pytest.mark.parametrize("key", ["abc def", "abc\tdef", "abc\rdef", "abc\ndef", "abcédef"])
def test_a_key_with_a_bad_character_is_refused_without_repeating_it(key: str) -> None:
    with pytest.raises(ValueError, match="can't have") as caught:
        ApiKey(key)
    assert key not in str(caught.value)
    assert "abc" not in str(caught.value)


@pytest.mark.parametrize("key", ["a1B2c3D4e5F6g7H8i9J0k1L2m3N4o5P6", "key-with_these.chars=="])
def test_keys_of_visible_ascii_are_accepted(key: str) -> None:
    assert ApiKey(key)._key == key  # pyright: ignore[reportPrivateUsage]


def test_iter_fetches_every_page(sent: list[httpx2.Request]) -> None:
    items = [dict(DEVICES[0], name=f"device {i}") for i in range(5)]
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=pages(items, sent)) as api:
        names = [device.name for device in api.devices.iter(SITE_ID, limit=2)]
    assert names == [f"device {i}" for i in range(5)]
    # Until ClientX's Offset can stop on totalCount (ClientX #281), the last
    # request gets an empty page.
    assert [request.url.params.get("offset", "0") for request in sent] == ["0", "2", "4", "5"]


@pytest.mark.anyio
async def test_async_iter_fetches_every_page(sent: list[httpx2.Request]) -> None:
    items = [dict(DEVICES[0], name=f"device {i}") for i in range(3)]
    async with AsyncUniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=pages(items, sent)) as api:
        names = [device.name async for device in await api.devices.iter(SITE_ID, limit=2)]
    assert len(names) == 3


def test_limit_zero_counts(sent: list[httpx2.Request]) -> None:
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=pages(DEVICES * 3, sent)) as api:
        page = api.devices.list(SITE_ID, limit=0)
    assert (page.total_count, page.data) == (len(DEVICES) * 3, [])


@pytest.mark.parametrize("limit", [-1, 201])
def test_limit_is_checked_before_sending(limit: int, serve: Serve, sent: list[httpx2.Request]) -> None:
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(None)) as api, pytest.raises(ValueError):
        api.devices.list(SITE_ID, limit=limit)
    assert sent == []


def test_the_default_site(serve: Serve, sent: list[httpx2.Request]) -> None:
    page = {"offset": 0, "limit": 200, "count": 1, "totalCount": 1, "data": [SITE]}
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(page)) as api:
        assert str(api.sites.default().id) == SITE_ID
    assert sent[0].url.params["filter"] == "internalReference.eq('default')"


def test_a_site_by_name_quotes_it(serve: Serve, sent: list[httpx2.Request]) -> None:
    page = {"offset": 0, "limit": 200, "count": 1, "totalCount": 1, "data": [SITE]}
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(page)) as api:
        api.sites.find("Bob's")
    assert sent[0].url.params["filter"] == "name.eq('Bob''s')"


@pytest.mark.parametrize("method", ["default", "find"])
def test_no_site_is_a_lookup_error(method: str, serve: Serve) -> None:
    empty = {"offset": 0, "limit": 200, "count": 0, "totalCount": 0, "data": []}
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(empty)) as api, pytest.raises(LookupError):
        api.sites.default() if method == "default" else api.sites.find("x")


@pytest.mark.anyio
@pytest.mark.parametrize("found", [True, False])
async def test_async_sites(found: bool, serve: Serve) -> None:
    data = [SITE] if found else []
    page = {"offset": 0, "limit": 200, "count": len(data), "totalCount": len(data), "data": data}
    async with AsyncUniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(page)) as api:
        if found:
            assert str((await api.sites.default()).id) == SITE_ID
            assert str((await api.sites.find("x")).id) == SITE_ID
        else:
            with pytest.raises(LookupError):
                await api.sites.default()
            with pytest.raises(LookupError):
                await api.sites.find("x")


@pytest.mark.parametrize(
    ("status", "body", "kind"),
    [
        (404, json.loads((SAMPLES / "err_404.json").read_text()), ApiError),
        (401, {"error": {"code": 401, "message": "Unauthorized"}}, ConsoleError),
        (429, {"code": "RATE", "httpStatusCode": 429, "message": "slow", "traceId": "t"}, ConnectorError),
    ],
)
def test_errors_decode_to_their_shape(status: int, body: object, kind: type, serve: Serve) -> None:
    with (
        UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(body, status=status)) as api,
        pytest.raises(StatusError) as caught,
    ):
        api.info.get()
    assert isinstance(api_error(caught.value), kind)


def test_an_unknown_guest_action_answer_is_an_error(serve: Serve) -> None:
    other = {"action": "AUTHORIZE_GUEST_ACCESS", "grantedAuthorization": {"authorizationMethod": "API",
             "authorizedAt": "2026-01-01T00:00:00Z", "expiresAt": "2026-01-01T01:00:00Z"}}  # fmt: skip
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(other)) as api:
        with pytest.raises(TypeError, match="guest unauthorization"):
            api.clients.unauthorize_guest(SITE_ID, SITE_ID)
    revoked = {"action": "UNAUTHORIZE_GUEST_ACCESS", "revokedAuthorization": other["grantedAuthorization"]}
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(revoked)) as api:
        with pytest.raises(TypeError, match="guest authorization"):
            api.clients.authorize_guest(SITE_ID, SITE_ID)


def test_auth_takes_any_httpx2_auth(serve: Serve, sent: list[httpx2.Request]) -> None:
    class Rotating(httpx2.Auth):
        def __init__(self) -> None:
            self.keys = iter(["first", "second"])

        def auth_flow(self, request: httpx2.Request) -> Generator[httpx2.Request, httpx2.Response]:
            request.headers["X-API-KEY"] = next(self.keys)
            yield request

    with UniFiNetwork.local("192.0.2.1", auth=Rotating(), transport=serve({"applicationVersion": "1"})) as api:
        api.info.get()
        api.info.get()
    assert [request.headers["X-API-KEY"] for request in sent] == ["first", "second"]


# Lazy loading: `import siteline` sets up no endpoint and loads no generated
# model; each resource, and each model, is imported on first use.


@pytest.mark.parametrize("client", [UniFiNetwork, AsyncUniFiNetwork])
def test_every_lazy_resource_loads(client: type[UniFiNetwork | AsyncUniFiNetwork]) -> None:
    # A mistake in a lazy mount, such as a misspelled path, shows on first
    # use: this finds it before a user does.
    load_lazy_resources(client)


# Run in a new interpreter, as this one has imported everything already.
IMPORTS_NOTHING = """
import sys

import siteline
import siteline.network.models
import siteline.protect.models

lazy = ("siteline.network._resources.", "siteline.network.models._", "siteline.protect.models._")
cheap = {
    "siteline.network.models._errors",
    "siteline.network.models._index",
    "siteline.network.models._page",
    "siteline.protect.models._errors",
    "siteline.protect.models._index",
}
loaded = sorted(name for name in sys.modules if name.startswith(lazy) and name not in cheap)
if loaded:
    sys.exit(f"Imported on import: {loaded}")
"""


def test_import_loads_no_resource_or_generated_model() -> None:
    result = subprocess.run([sys.executable, "-c", IMPORTS_NOTHING], capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr


def test_a_model_loads_only_its_module() -> None:
    check = """
import sys

from siteline.network.models import SiteOverview

loaded = sorted(name for name in sys.modules if name.startswith("siteline.network.models._"))
expected = ["siteline.network.models._errors", "siteline.network.models._index", "siteline.network.models._page",
            "siteline.network.models._sites"]
if loaded != expected:
    sys.exit(f"Loaded {loaded}")
"""
    result = subprocess.run([sys.executable, "-c", check], capture_output=True, text=True, timeout=60)
    assert result.returncode == 0, result.stderr


def test_an_unknown_model_is_an_attribute_error() -> None:
    import siteline.network.models  # noqa: PLC0415

    with pytest.raises(AttributeError, match="has no attribute 'Nope'"):
        siteline.network.models.Nope  # noqa: B018
    assert "WifiBroadcastDetails" in dir(siteline.network.models)

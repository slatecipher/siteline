"""The Site Manager clients: every operation, paging, errors and the models.

The bodies are redacted live answers (`test/fixtures/live/site_manager/`),
and the spec's own examples where the account had none (SD-WAN, the ISP
query).
"""

import json
import re
import tomllib
from collections.abc import Callable, Mapping
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import httpx2
import pytest
from clientx import StatusError
from clientx.fastmcp import fastmcp_tool
from clientx.tools import list_tools
from fastmcp import Client, FastMCP

from siteline import ApiKey, AsyncUniFiSiteManager, UniFiSiteManager
from siteline.site_manager import models as m

ROOT = Path(__file__).resolve().parent.parent
LIVE = ROOT / "test" / "fixtures" / "live" / "site_manager"
SPEC = json.loads((ROOT / "spec" / "site-manager.json").read_text())

# The spec's operations siteline leaves out, as conformance.toml records them.
SKIPS = next(
    client["skip"]
    for client in tomllib.loads((ROOT / "conformance.toml").read_text())["client"]
    if client["package"] == "siteline.site_manager"
)
LEFT_OUT = {
    (verb.upper(), path)
    for path, item in SPEC["paths"].items()
    for verb, operation in item.items()
    if verb != "parameters" and operation["operationId"] in SKIPS
}

TIMESTAMP = re.compile(r"^\d{4}-\d\d-\d\dT")
MASK = "**********"

type Serve = Callable[..., httpx2.MockTransport]
type Route = Callable[[Mapping[str, object]], httpx2.MockTransport]


def live(name: str) -> Any:
    return json.loads((LIVE / f"{name}.json").read_text())


def spec_example(path: str, verb: str = "get") -> Any:
    content = SPEC["paths"][path][verb]["responses"]["200"]["content"]["application/json"]
    return content.get("example") or next(iter(content["examples"].values()))["value"]


def sync(transport: httpx2.MockTransport) -> UniFiSiteManager:
    return UniFiSiteManager(auth=ApiKey("k"), transport=transport, retry=None)


def asynchronous(transport: httpx2.MockTransport) -> AsyncUniFiSiteManager:
    return AsyncUniFiSiteManager(auth=ApiKey("k"), transport=transport, retry=None)


# --- Every operation, sync and async ------------------------------------------
# (verb, spec path, sent path, answer, sync call, async call, check)
OPERATIONS: list[tuple[str, str, str, Callable[[], Any], Any, Any, Callable[[Any], bool]]] = [
    (
        "GET",
        "/v1/whoami",
        "/v1/whoami",
        lambda: live("whoami"),
        lambda site_manager: site_manager.key_access(),
        lambda site_manager: site_manager.key_access(),
        lambda r: isinstance(r, m.KeyAccess) and r.reach[0].surface == "site-manager",
    ),
    (
        "GET",
        "/v1/hosts",
        "/v1/hosts",
        lambda: live("hosts"),
        lambda site_manager: site_manager.hosts.list(page_size=1),
        lambda site_manager: site_manager.hosts.list(page_size=1),
        lambda r: isinstance(r, m.TokenPage) and r.next_token is None and r.data[0].type == "console",
    ),
    (
        "GET",
        "/v1/hosts/{id}",
        "/v1/hosts/h:1",
        lambda: live("host"),
        lambda site_manager: site_manager.hosts.get("h:1"),
        lambda site_manager: site_manager.hosts.get("h:1"),
        lambda r: isinstance(r, m.Host) and r.reported_state is not None,
    ),
    (
        "GET",
        "/v1/sites",
        "/v1/sites",
        lambda: live("sites"),
        lambda site_manager: site_manager.sites.list(),
        lambda site_manager: site_manager.sites.list(),
        lambda r: r.data[0].statistics.counts.total_device == 5,
    ),
    (
        "GET",
        "/v1/devices",
        "/v1/devices",
        lambda: live("devices"),
        lambda site_manager: site_manager.devices.list(host_ids=["h:1"]),
        lambda site_manager: site_manager.devices.list(host_ids=["h:1"]),
        lambda r: isinstance(r.data[0], m.HostDevices) and len(r.data[0].devices) == 3,
    ),
    (
        "GET",
        "/v1/isp-metrics/{type}",
        "/v1/isp-metrics/5m",
        lambda: live("isp-5m"),
        lambda site_manager: site_manager.isp_metrics.get("5m", duration="24h"),
        lambda site_manager: site_manager.isp_metrics.get("5m", duration="24h"),
        lambda r: r[0].periods[0].data.wan.download_kbps == 942000,
    ),
    (
        "POST",
        "/v1/isp-metrics/{type}/query",
        "/v1/isp-metrics/1h/query",
        lambda: spec_example("/v1/isp-metrics/{type}/query", "post"),
        lambda site_manager: site_manager.isp_metrics.query(
            "1h", m.IspQuery(sites=[m.IspQuerySite(host_id="h:1", site_id="s")])
        ),
        lambda site_manager: site_manager.isp_metrics.query(
            "1h", m.IspQuery(sites=[m.IspQuerySite(host_id="h:1", site_id="s")])
        ),
        lambda r: isinstance(r, m.IspQueryAnswer) and r.metrics[0].metric_type == "5m",
    ),
    (
        "GET",
        "/v1/sd-wan-configs",
        "/v1/sd-wan-configs",
        lambda: spec_example("/v1/sd-wan-configs"),
        lambda site_manager: site_manager.sd_wan.list(),
        lambda site_manager: site_manager.sd_wan.list(),
        lambda r: r[0].type == "sdwan-hbsp",
    ),
    (
        "GET",
        "/v1/sd-wan-configs/{id}",
        "/v1/sd-wan-configs/c1",
        lambda: spec_example("/v1/sd-wan-configs/{id}"),
        lambda site_manager: site_manager.sd_wan.get("c1"),
        lambda site_manager: site_manager.sd_wan.get("c1"),
        lambda r: isinstance(r, m.SdWanConfig) and len(r.spokes) == 2,
    ),
    (
        "GET",
        "/v1/sd-wan-configs/{id}/status",
        "/v1/sd-wan-configs/c1/status",
        lambda: spec_example("/v1/sd-wan-configs/{id}/status"),
        lambda site_manager: site_manager.sd_wan.status("c1"),
        lambda site_manager: site_manager.sd_wan.status("c1"),
        lambda r: isinstance(r, m.SdWanStatus) and r.spokes[0].connections[0].tunnels[0].status == "connected",
    ),
]
IDS = [f"{verb} {path}" for verb, path, *_ in OPERATIONS]


def test_the_operations_cover_the_spec() -> None:
    ops = {(verb.upper(), path) for path, item in SPEC["paths"].items() for verb in item if verb != "parameters"}
    covered = {(verb, path) for verb, path, *_ in OPERATIONS}
    assert covered | LEFT_OUT == ops
    assert not covered & LEFT_OUT


@pytest.mark.parametrize(("verb", "spec_path", "path", "answer", "call", "acall", "check"), OPERATIONS, ids=IDS)
def test_each_operation(
    serve: Serve, sent: list[httpx2.Request], verb: str, spec_path: str, path: str, answer: Any, call: Any, acall: Any,
    check: Any,
) -> None:  # fmt: skip
    with sync(serve(answer())) as site_manager:
        assert check(call(site_manager))
    assert (sent[0].method, sent[0].url.path) == (verb, path)
    assert sent[0].headers["X-API-KEY"] == "k"
    assert sent[0].url.host == "api.ui.com"


@pytest.mark.anyio
@pytest.mark.parametrize(("verb", "spec_path", "path", "answer", "call", "acall", "check"), OPERATIONS, ids=IDS)
async def test_each_operation_async(
    serve: Serve, sent: list[httpx2.Request], verb: str, spec_path: str, path: str, answer: Any, call: Any, acall: Any,
    check: Any,
) -> None:  # fmt: skip
    async with asynchronous(serve(answer())) as site_manager:
        assert check(await acall(site_manager))
    assert (sent[0].method, sent[0].url.path) == (verb, path)


# --- What each call sends -----------------------------------------------------
def test_lists_send_the_page_size_and_token(serve: Serve, sent: list[httpx2.Request]) -> None:
    with sync(serve(live("hosts"))) as site_manager:
        site_manager.hosts.list(page_size=10, next_token="abc")
    assert dict(sent[0].url.params) == {"pageSize": "10", "nextToken": "abc"}


def test_devices_send_host_ids_and_since(serve: Serve, sent: list[httpx2.Request]) -> None:
    with sync(serve(live("devices"))) as site_manager:
        site_manager.devices.list(host_ids=["a:1", "b:2"], since=datetime(2026, 12, 1, tzinfo=UTC))
    assert sent[0].url.params.get_list("hostIds[]") == ["a:1", "b:2"]
    assert sent[0].url.params["time"].startswith("2026-12-01T00:00:00")


def test_isp_metrics_send_the_range(serve: Serve, sent: list[httpx2.Request]) -> None:
    begin, end = datetime(2026, 12, 1, tzinfo=UTC), datetime(2026, 12, 2, tzinfo=UTC)
    with sync(serve(live("isp-5m"))) as site_manager:
        site_manager.isp_metrics.get("1h", begin=begin, end=end)
    assert sent[0].url.params["beginTimestamp"].startswith("2026-12-01T00:00:00")
    assert sent[0].url.params["endTimestamp"].startswith("2026-12-02T00:00:00")


def test_the_isp_query_sends_its_sites(serve: Serve, sent: list[httpx2.Request]) -> None:
    query = m.IspQuery(
        sites=[m.IspQuerySite(host_id="h:1", site_id="s1", begin_timestamp=datetime(2026, 1, 1, tzinfo=UTC))]
    )
    with sync(serve(spec_example("/v1/isp-metrics/{type}/query", "post"))) as site_manager:
        site_manager.isp_metrics.query("5m", query)
    sites = json.loads(sent[0].content)["sites"]
    assert sites[0]["hostId"] == "h:1"
    assert sites[0]["siteId"] == "s1"
    assert sites[0]["beginTimestamp"].startswith("2026-01-01T00:00:00")


# --- The internet summary -----------------------------------------------------
START = datetime(2026, 12, 1, tzinfo=UTC)


def period(hour: int, **wan: object) -> dict[str, object]:
    fine = {
        "avgLatency": 10, "maxLatency": 20, "download_kbps": 900, "upload_kbps": 30, "packetLoss": 0, "uptime": 100,
        "downtime": 0, "ispName": "ISP A",
    }  # fmt: skip
    return {"metricTime": (START + timedelta(hours=hour)).isoformat(), "data": {"wan": fine | wan}}


def metrics(*periods: dict[str, object]) -> dict[str, object]:
    return {"data": [{"metricType": "1h", "hostId": "h:1", "siteId": "s", "periods": list(periods)}]}


WEEK = timedelta(days=7)


@pytest.mark.parametrize(
    ("duration", "interval"),
    [(timedelta(hours=1), "5m"), (timedelta(hours=24), "5m"), (timedelta(hours=25), "1h"), (timedelta(days=30), "1h")],
    ids=["1h", "24h", "25h", "30d"],
)
def test_a_summary_reads_the_finest_interval_its_range_takes(
    serve: Serve, sent: list[httpx2.Request], duration: timedelta, interval: str
) -> None:
    with sync(serve(live("isp-5m"))) as site_manager:
        site_manager.isp_metrics.summary(duration)
    assert sent[0].url.path == f"/v1/isp-metrics/{interval}"
    assert set(sent[0].url.params) == {"beginTimestamp"}
    begin = datetime.fromisoformat(sent[0].url.params["beginTimestamp"])
    assert abs(datetime.now(UTC) - duration - begin) < timedelta(minutes=1)


@pytest.mark.parametrize("duration", [timedelta(minutes=59), timedelta(days=31)], ids=["59m", "31d"])
def test_a_summary_refuses_a_range_the_api_has_no_data_for(
    serve: Serve, sent: list[httpx2.Request], duration: timedelta
) -> None:
    with sync(serve(live("isp-5m"))) as site_manager, pytest.raises(ValueError, match="from 1 hour to 30 days"):
        site_manager.isp_metrics.summary(duration)
    assert not sent


@pytest.mark.anyio
async def test_a_model_gives_a_summary_an_iso_duration(serve: Serve, sent: list[httpx2.Request]) -> None:
    tools = list_tools(sync(serve(live("isp-5m"))))
    async with Client(FastMCP("test", tools=[fastmcp_tool(tool) for tool in tools])) as mcp:
        await mcp.call_tool("isp_metrics_summary", {"duration": "PT6H"})
        await mcp.call_tool("isp_metrics_summary", {"duration": "P3D"})
        refused = await mcp.call_tool("isp_metrics_summary", {"duration": "P90D"}, raise_on_error=False)
    assert [request.url.path for request in sent] == ["/v1/isp-metrics/5m", "/v1/isp-metrics/1h"]
    assert refused.is_error
    assert "less than or equal to 30 days" in str(refused.content)


@pytest.mark.anyio
async def test_a_summary_of_a_live_answer(serve: Serve) -> None:
    with sync(serve(live("isp-5m"))) as site_manager:
        summaries = site_manager.isp_metrics.summary()
    async with asynchronous(serve(live("isp-5m"))) as site_manager:
        assert await site_manager.isp_metrics.summary() == summaries
    [summary] = summaries
    assert summary.interval == "5m"
    assert (summary.periods, summary.missing_periods) == (3, 0)
    assert (summary.avg_latency, summary.max_latency) == (16, 17)
    assert summary.download_kbps == m.IspSpeed(lowest=942000, latest=942000, highest=942000)
    assert (summary.downtime, summary.problem_count, summary.problems) == (0, 0, [])


def test_a_summary_lists_what_went_wrong(serve: Serve) -> None:
    # Out of order, with a failover, and hours 3 and 4 missing.
    answer = metrics(
        period(5, ispName="ISP B", download_kbps=100, avgLatency=41, maxLatency=95),
        period(0),
        period(1, downtime=30, uptime=99),
        period(2, packetLoss=3),
    )
    with sync(serve(answer)) as site_manager:
        [summary] = site_manager.isp_metrics.summary(WEEK)
    assert (summary.begin, summary.end) == (START, START + timedelta(hours=5))
    assert (summary.periods, summary.missing_periods) == (4, 2)
    assert summary.isp_names == ["ISP A", "ISP B"]
    assert (summary.avg_latency, summary.max_latency) == (17.8, 95)
    assert summary.download_kbps == m.IspSpeed(lowest=100, latest=100, highest=900)
    assert (summary.downtime, summary.problem_count) == (30, 2)
    assert [(p.metric_time.hour, p.downtime, p.packet_loss) for p in summary.problems] == [(1, 30, 0), (2, 0, 3)]


def test_a_summary_lists_only_the_worst_of_many_problems(serve: Serve) -> None:
    answer = metrics(*(period(hour, packetLoss=1) for hour in range(23)), period(23, downtime=60, uptime=98))
    with sync(serve(answer)) as site_manager:
        [summary] = site_manager.isp_metrics.summary(WEEK)
    assert summary.problem_count == 24
    assert len(summary.problems) == 20
    assert summary.problems[-1].downtime == 60
    assert summary.problems == sorted(summary.problems, key=lambda problem: problem.metric_time)


def test_a_summary_counts_periods_without_measurements_as_missing(serve: Serve) -> None:
    empty = {"metricTime": START.isoformat(), "data": {}}
    with sync(serve(metrics(empty))) as site_manager:
        [summary] = site_manager.isp_metrics.summary(WEEK)
    assert (summary.periods, summary.missing_periods) == (0, 1)
    assert (summary.avg_latency, summary.max_latency, summary.download_kbps) == (None, None, None)


def test_a_summary_of_no_periods(serve: Serve) -> None:
    with sync(serve(metrics())) as site_manager:
        [summary] = site_manager.isp_metrics.summary(WEEK)
    assert (summary.begin, summary.end, summary.periods, summary.missing_periods) == (None, None, 0, 0)


# --- Paging -------------------------------------------------------------------
def test_iter_follows_next_token_until_it_is_missing(sent: list[httpx2.Request]) -> None:
    host = live("hosts")["data"][0]
    pages = [{"data": [host], "nextToken": "t1"}, {"data": [host], "nextToken": "t2"}, {"data": [host]}]

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        return httpx2.Response(200, json=pages[len(sent) - 1])

    with sync(httpx2.MockTransport(handler)) as site_manager:
        hosts = list(site_manager.hosts.iter(page_size=1))
    assert len(hosts) == 3
    assert [r.url.params.get("nextToken") for r in sent] == [None, "t1", "t2"]


@pytest.mark.anyio
async def test_async_iter_follows_next_token(sent: list[httpx2.Request]) -> None:
    site = live("sites")["data"][0]
    pages = [{"data": [site], "nextToken": "t1"}, {"data": [site], "nextToken": ""}]

    def handler(request: httpx2.Request) -> httpx2.Response:
        sent.append(request)
        return httpx2.Response(200, json=pages[len(sent) - 1])

    async with asynchronous(httpx2.MockTransport(handler)) as site_manager:
        sites = [site async for site in await site_manager.sites.iter()]
    assert len(sites) == 2


# --- Errors -------------------------------------------------------------------
@pytest.mark.parametrize(("name", "status", "code"), [("host-404", 404, "DATA_NOT_FOUND"), ("sites-400", 400, None)])
def test_an_error_body_is_a_site_manager_error(serve: Serve, name: str, status: int, code: str | None) -> None:
    with sync(serve(live(name), status)) as site_manager, pytest.raises(StatusError) as raised:
        site_manager.hosts.get("missing:0")
    assert isinstance(raised.value.body, m.SiteManagerError)
    assert raised.value.body.http_status_code == status
    assert raised.value.body.code == code


# --- Models -------------------------------------------------------------------
LIVE_MODELS = [
    ("whoami", m.KeyAccess, True),
    ("host", m.Host, True),
    ("hosts", m.TokenPage[m.Host], False),
    ("sites", m.TokenPage[m.Site], False),
    ("devices", m.TokenPage[m.HostDevices], False),
]


def same_or_none(dumped: object, sample: object) -> bool:
    """Whether each dumped value is the sample's, with "" read as `None`.

    A `Redacted` value dumps as the mask: the test that a host hides its
    owner, location and serial checks those against the sample.
    """
    if isinstance(dumped, dict):
        return isinstance(sample, dict) and all(
            same_or_none(value, sample.get(key)) for key, value in dumped.items() if key in sample or value is not None
        )
    if isinstance(dumped, list):
        return isinstance(sample, list) and len(dumped) == len(sample) and all(map(same_or_none, dumped, sample))
    if isinstance(dumped, str) and isinstance(sample, str) and TIMESTAMP.match(dumped):
        return datetime.fromisoformat(dumped) == datetime.fromisoformat(sample)
    if dumped == MASK and sample not in (None, ""):
        return True
    return dumped == sample or (dumped is None and sample == "") or str(dumped) == str(sample)


@pytest.mark.parametrize(("name", "kind", "in_data"), LIVE_MODELS, ids=[n for n, *_ in LIVE_MODELS])
def test_live_samples_keep_every_declared_field(name: str, kind: Any, in_data: bool) -> None:
    sample = live(name)
    sample = sample["data"] if in_data else sample
    model = kind.model_validate(sample)
    dumped = model.model_dump(mode="json", by_alias=True, exclude_unset=True)
    assert same_or_none(json.loads(json.dumps(dumped)), sample)


def test_empty_strings_are_none() -> None:
    device = m.TokenPage[m.HostDevices].model_validate(live("devices")).data[0].devices[0]
    assert device.update_available is None
    assert device.note is None
    host = m.Host.model_validate(spec_example("/v1/hosts/{id}")["data"])
    assert host.registration_time is None  # "" in the spec's example


def test_an_isp_query_tells_when_sites_were_left_out() -> None:
    content = SPEC["paths"]["/v1/isp-metrics/{type}/query"]["post"]["responses"]["200"]["content"]
    answer = m.IspQueryAnswer.model_validate(
        content["application/json"]["examples"]["partial success"]["value"]["data"]
    )
    assert answer.status == "partialSuccess"
    assert answer.message is not None
    assert m.IspQueryAnswer.model_validate({"metrics": []}).status is None


def test_an_sd_wan_status_tells_what_is_wrong() -> None:
    status = m.SdWanStatus.model_validate(spec_example("/v1/sd-wan-configs/{id}/status")["data"])
    assert status.generate_status == "OK"
    assert status.last_generated_at == 1739454923342
    hub, spoke = status.hubs[0], status.spokes[0]
    assert hub.networks[0].name == "Default"
    assert spoke.routes[0].route_value == "172.16.1.0/24"
    assert hub.primary_wan_status is not None
    assert hub.primary_wan_status.internet_issues == []
    assert hub.secondary_wan_status is not None
    assert hub.secondary_wan_status.internet_issues == []  # null for an unused WAN


def test_a_spoke_ranks_its_hubs() -> None:
    config = m.SdWanConfig.model_validate(spec_example("/v1/sd-wan-configs/{id}")["data"])
    assert config.spokes[0].hubs_priority is None
    spoke = m.SdWanNode.model_validate({**config.spokes[0].model_dump(by_alias=True), "hubsPriority": ["h1", "h2"]})
    assert spoke.hubs_priority == ["h1", "h2"]


def test_a_host_tells_which_apps_are_installed() -> None:
    host = m.Host.model_validate(live("host")["data"])
    assert host.reported_state is not None
    apps = {app.name: app for app in host.reported_state.apps}
    assert apps["network"].is_installed
    assert apps["network"].version == "11.1.61"
    assert not apps["protect"].is_installed
    assert apps["protect"].version is None


def test_a_host_hides_its_owner_location_and_serial() -> None:
    sample = live("host")["data"]
    host = m.Host.model_validate(sample)
    state, user = host.reported_state, host.user_data
    assert state and state.location and state.hardware and user
    location, hardware = sample["reportedState"]["location"], sample["reportedState"]["hardware"]
    redacted = [
        (user.full_name, sample["userData"]["fullName"]),
        (user.email, sample["userData"]["email"]),
        (user.permissions, sample["userData"]["permissions"]),
        (state.location.latitude, location["lat"]),
        (state.location.longitude, location["long"]),
        (state.location.text, location["text"]),
        (state.hardware.serial_number, hardware["serialno"]),
    ]
    # Python reads each value...
    for value, expected in redacted:
        assert value is not None
        assert value.get_secret_value() == expected
    # ...which repr, logs and dumps never show.
    shown = repr(host) + json.dumps(host.model_dump(mode="json", by_alias=True))
    for private in (
        sample["userData"]["fullName"],
        sample["userData"]["email"],
        location["text"],
        hardware["serialno"],
    ):
        assert private not in shown
    assert not any(permission in shown for permission in sample["userData"]["permissions"])
    dumped = host.model_dump(mode="json")
    assert dumped["reportedState"]["location"] == {"lat": MASK, "long": MASK, "text": MASK}


def test_redacted_text_is_none_when_empty() -> None:
    hardware = m.HostHardware.model_validate({"serialno": ""})
    assert hardware.serial_number is None


@pytest.mark.anyio
async def test_an_ai_tool_never_sees_a_hosts_private_fields() -> None:
    sample = live("host")
    transport = httpx2.MockTransport(lambda _: httpx2.Response(200, json=sample))
    server = FastMCP("test", tools=[fastmcp_tool(tool) for tool in list_tools(sync(transport))])
    async with Client(server) as mcp:
        result = await mcp.call_tool("hosts_get", {"host_id": "h:1"})
    text = json.dumps(result.structured_content)
    assert MASK in text
    for private in (sample["data"]["userData"]["email"], sample["data"]["reportedState"]["hardware"]["serialno"]):
        assert private not in text


# --- Tools --------------------------------------------------------------------
def test_every_tool_reads() -> None:
    tools = {tool.name: tool for tool in list_tools(UniFiSiteManager(auth=ApiKey("k")))}
    assert set(tools) == {
        "key_access",
        "hosts_get",
        "hosts_list",
        "sites_list",
        "devices_list",
        "isp_metrics_get",
        "isp_metrics_query",
        "isp_metrics_summary",
        "sd_wan_get",
        "sd_wan_status",
        "sd_wan_list",
    }
    for tool in tools.values():
        assert tool.read_only, tool.name
        assert not tool.destructive, tool.name

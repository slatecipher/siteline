"""Every operation of the spec, called through both clients.

For each of the spec's operations, a call: it must send the method and path
the spec gives, with the body built from the spec's own minimal example
equal to that example, and decode the spec's minimal response. The table
must cover the spec's operations exactly.
"""

import inspect
import json
import re
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any
from uuid import UUID

import httpx2
import pytest
from pydantic import TypeAdapter

from siteline import ApiKey, AsyncUniFiNetwork, UniFiNetwork
from siteline.network._resources.acl import AclRuleBody
from siteline.network._resources.dns import DnsPolicyBody
from siteline.network._resources.networks import NetworkBody
from siteline.network._resources.traffic_lists import TrafficListBody
from siteline.network._resources.wifi import WifiBody
from siteline.network.models import (
    AclRuleOrdering,
    FirewallPolicyCreateUpdate,
    FirewallPolicyOrdering,
    FirewallZoneCreateUpdate,
    Page,
)

S = UUID("6a2f4d1e-0000-4000-8000-000000000001")  # every ID in a path
ID = str(S)

type Call = Callable[[Any, Any], Any]
type Serve = Callable[..., httpx2.MockTransport]


def body(kind: Any, example: object) -> Any:
    return TypeAdapter(kind).validate_python(example)


@dataclass(frozen=True)
class Op:
    """One call: what it runs, and what it should send, if not the example."""

    call: Call
    sent: object = "example"  # the JSON body expected: the example, or this
    query: Mapping[str, str] = field(default_factory=dict[str, str])
    response: str | None = None  # a schema to answer with, not the spec's


LIST = {"offset": "0", "limit": "0", "filter": "id.eq(1)"}
PAGE = {"offset": 0, "limit": 0, "filter": "id.eq(1)"}
ZONES = {"sourceFirewallZoneId": ID, "destinationFirewallZoneId": ID}

OPERATIONS: dict[str, Op] = {
    "getInfo": Op(lambda a, _: a.info.get()),
    "getSiteOverviewPage": Op(lambda a, _: a.sites.list(**PAGE), query=LIST),
    "getCountries": Op(lambda a, _: a.countries.list(**PAGE), query=LIST),
    "getDpiApplications": Op(lambda a, _: a.dpi.applications.list(**PAGE), query=LIST),
    "getDpiApplicationCategories": Op(lambda a, _: a.dpi.categories.list(**PAGE), query=LIST),
    "getPendingDevicePage": Op(lambda a, _: a.devices.pending.list(**PAGE), query=LIST),
    # Devices
    "getAdoptedDeviceOverviewPage": Op(lambda a, _: a.devices.list(S, **PAGE), query=LIST),
    "getAdoptedDeviceDetails": Op(lambda a, _: a.devices.get(S, S)),
    "getAdoptedDeviceLatestStatistics": Op(lambda a, _: a.devices.statistics(S, S)),
    "adoptDevice": Op(lambda a, e: a.devices.adopt(S, e["macAddress"], ignore_device_limit=e["ignoreDeviceLimit"])),
    "removeDevice": Op(lambda a, _: a.devices.remove(S, S)),
    "executeAdoptedDeviceAction": Op(lambda a, _: a.devices.restart(S, S), sent={"action": "RESTART"}),
    "executePortAction": Op(lambda a, _: a.devices.power_cycle_port(S, S, 5), sent={"action": "POWER_CYCLE"}),
    "getDeviceTagPage": Op(lambda a, _: a.device_tags.list(S, **PAGE), query=LIST),
    # Clients
    "getConnectedClientOverviewPage": Op(lambda a, _: a.clients.list(S, **PAGE), query=LIST),
    "getConnectedClientDetails": Op(lambda a, _: a.clients.get(S, S)),
    "executeConnectedClientAction": Op(
        lambda a, _: a.clients.authorize_guest(S, S, time_limit_minutes=60),
        sent={"action": "AUTHORIZE_GUEST_ACCESS", "timeLimitMinutes": 60},
        response="Guest access authorization response",
    ),
    "executeConnectedClientAction/unauthorize": Op(
        lambda a, _: a.clients.unauthorize_guest(S, S),
        sent={"action": "UNAUTHORIZE_GUEST_ACCESS"},
        response="Guest access unauthorization response",
    ),
    # Networks and WANs
    "getNetworksOverviewPage": Op(lambda a, _: a.networks.list(S, **PAGE), query=LIST),
    "getNetworkDetails": Op(lambda a, _: a.networks.get(S, S)),
    "getNetworkReferences": Op(lambda a, _: a.networks.references(S, S)),
    "createNetwork": Op(lambda a, e: a.networks.create(S, body(NetworkBody, e))),
    "updateNetwork": Op(lambda a, e: a.networks.update(S, S, body(NetworkBody, e))),
    "deleteNetwork": Op(lambda a, _: a.networks.delete(S, S, force=True), query={"force": "true"}),
    "getWansOverviewPage": Op(lambda a, _: a.wans.list(S, offset=0, limit=0), query={"offset": "0", "limit": "0"}),
    # WiFi
    "getWifiBroadcastPage": Op(lambda a, _: a.wifi.list(S, **PAGE), query=LIST),
    "getWifiBroadcastDetails": Op(lambda a, _: a.wifi.get(S, S)),
    "createWifiBroadcast": Op(lambda a, e: a.wifi.create(S, body(WifiBody, e))),
    "updateWifiBroadcast": Op(lambda a, e: a.wifi.update(S, S, body(WifiBody, e))),
    "deleteWifiBroadcast": Op(lambda a, _: a.wifi.delete(S, S, force=False), query={"force": "false"}),
    # Hotspot
    "getGuests": Op(lambda a, _: a.guests.list(S, **PAGE), query=LIST),
    "getGuest": Op(lambda a, _: a.guests.get(S, S)),
    "unauthorizeGuest": Op(lambda a, _: a.guests.end_access(S, S)),
    "unauthorizeGuests": Op(
        lambda a, _: a.guests.end_access_matching(S, "expired.eq(true)"), query={"filter": "expired.eq(true)"}
    ),
    "issuePersonalWifiPassword": Op(lambda a, _: a.guests.issue_wifi_password(S, S)),
    "revokePersonalWifiPassword": Op(lambda a, _: a.guests.revoke_wifi_password(S, S)),
    "getVouchers": Op(lambda a, _: a.vouchers.list(S, **PAGE), query=LIST),
    "getVoucher": Op(lambda a, _: a.vouchers.get(S, S)),
    "createVouchers": Op(lambda a, e: a.vouchers.create(S, name=e["name"], time_limit_minutes=e["timeLimitMinutes"])),
    "deleteVoucher": Op(lambda a, _: a.vouchers.delete(S, S)),
    "deleteVouchers": Op(
        lambda a, _: a.vouchers.delete_matching(S, "expired.eq(true)"), query={"filter": "expired.eq(true)"}
    ),
    # Firewall
    "getFirewallZones": Op(lambda a, _: a.firewall_zones.list(S, **PAGE), query=LIST),
    "getFirewallZone": Op(lambda a, _: a.firewall_zones.get(S, S)),
    "createFirewallZone": Op(lambda a, e: a.firewall_zones.create(S, body(FirewallZoneCreateUpdate, e))),
    "updateFirewallZone": Op(lambda a, e: a.firewall_zones.update(S, S, body(FirewallZoneCreateUpdate, e))),
    "deleteFirewallZone": Op(lambda a, _: a.firewall_zones.delete(S, S)),
    "getFirewallPolicies": Op(lambda a, _: a.firewall_policies.list(S, **PAGE), query=LIST),
    "getFirewallPolicy": Op(lambda a, _: a.firewall_policies.get(S, S)),
    "createFirewallPolicy": Op(lambda a, e: a.firewall_policies.create(S, body(FirewallPolicyCreateUpdate, e))),
    "updateFirewallPolicy": Op(lambda a, e: a.firewall_policies.update(S, S, body(FirewallPolicyCreateUpdate, e))),
    "patchFirewallPolicy": Op(
        lambda a, _: a.firewall_policies.set_logging(S, S, logging_enabled=False), sent={"loggingEnabled": False}
    ),
    "deleteFirewallPolicy": Op(lambda a, _: a.firewall_policies.delete(S, S)),
    "getFirewallPolicyOrdering": Op(lambda a, _: a.firewall_policies.get_order(S, S, S), query=ZONES),
    "updateFirewallPolicyOrdering": Op(
        lambda a, e: a.firewall_policies.set_order(S, S, S, body(FirewallPolicyOrdering, e)), query=ZONES
    ),
    # ACL
    "getAclRulePage": Op(lambda a, _: a.acl_rules.list(S, **PAGE), query=LIST),
    "getAclRule": Op(lambda a, _: a.acl_rules.get(S, S)),
    "createAclRule": Op(lambda a, e: a.acl_rules.create(S, body(AclRuleBody, e))),
    "updateAclRule": Op(lambda a, e: a.acl_rules.update(S, S, body(AclRuleBody, e))),
    "deleteAclRule": Op(lambda a, _: a.acl_rules.delete(S, S)),
    "getAclRuleOrdering": Op(lambda a, _: a.acl_rules.get_order(S)),
    "updateAclRuleOrdering": Op(lambda a, e: a.acl_rules.set_order(S, body(AclRuleOrdering, e))),
    # DNS
    "getDnsPolicyPage": Op(lambda a, _: a.dns_policies.list(S, **PAGE), query=LIST),
    "getDnsPolicy": Op(lambda a, _: a.dns_policies.get(S, S)),
    "createDnsPolicy": Op(lambda a, e: a.dns_policies.create(S, body(DnsPolicyBody, e))),
    "updateDnsPolicy": Op(lambda a, e: a.dns_policies.update(S, S, body(DnsPolicyBody, e))),
    "deleteDnsPolicy": Op(lambda a, _: a.dns_policies.delete(S, S)),
    # Traffic matching lists
    "getTrafficMatchingLists": Op(lambda a, _: a.traffic_lists.list(S, **PAGE), query=LIST),
    "getTrafficMatchingList": Op(lambda a, _: a.traffic_lists.get(S, S)),
    "createTrafficMatchingList": Op(lambda a, e: a.traffic_lists.create(S, body(TrafficListBody, e))),
    "updateTrafficMatchingList": Op(lambda a, e: a.traffic_lists.update(S, S, body(TrafficListBody, e))),
    "deleteTrafficMatchingList": Op(lambda a, _: a.traffic_lists.delete(S, S)),
    # Switching, VPN, RADIUS
    "getLagPage": Op(lambda a, _: a.lags.list(S, **PAGE), query=LIST),
    "getLag": Op(lambda a, _: a.lags.get(S, S)),
    "getMcLagDomainPage": Op(lambda a, _: a.mc_lag_domains.list(S, **PAGE), query=LIST),
    "getMcLagDomain": Op(lambda a, _: a.mc_lag_domains.get(S, S)),
    "getSwitchStackPage": Op(lambda a, _: a.switch_stacks.list(S, **PAGE), query=LIST),
    "getSwitchStack": Op(lambda a, _: a.switch_stacks.get(S, S)),
    "getVpnServerPage": Op(lambda a, _: a.vpn_servers.list(S, **PAGE), query=LIST),
    "getSiteToSiteVpnTunnelPage": Op(lambda a, _: a.vpn_tunnels.list(S, **PAGE), query=LIST),
    "getRadiusProfileOverviewPage": Op(lambda a, _: a.radius_profiles.list(S, **PAGE), query=LIST),
}


def operations(spec: Mapping[str, Any]) -> dict[str, tuple[str, str, Mapping[str, Any]]]:
    """The spec's operations: operation ID to method, path and operation."""
    found: dict[str, tuple[str, str, Mapping[str, Any]]] = {}
    for path, item in spec["paths"].items():
        for method, operation in item.items():
            if method in {"get", "post", "put", "patch", "delete"}:
                found[operation["operationId"]] = (method.upper(), path, operation)
    return found


def test_the_table_covers_every_operation(spec: Mapping[str, Any]) -> None:
    covered = {name.split("/")[0] for name in OPERATIONS}
    assert covered == set(operations(spec))
    assert len(covered) == 79


def schema_of(operation: Mapping[str, Any], part: str) -> Mapping[str, Any] | None:
    if part == "request":
        content = operation.get("requestBody", {}).get("content", {})
    else:
        response = next((operation["responses"][code] for code in ("200", "201") if code in operation["responses"]), {})
        content = response.get("content", {})
    return content.get("application/json", {}).get("schema")


def answer(spec: Mapping[str, Any], operation: Mapping[str, Any], op: Op, example: Callable[..., Any]) -> object:
    """The console's answer: the spec's minimal one; a page has an item."""
    if op.response is not None:
        return example({"$ref": f"#/components/schemas/{op.response}"})
    schema = schema_of(operation, "response")
    if schema is None:
        return None
    value = example(schema)
    if isinstance(value, dict) and "data" in value and "totalCount" in value:
        page_schema = spec["components"]["schemas"][schema["$ref"].rsplit("/", 1)[-1]]
        value["data"] = [example(page_schema["properties"]["data"]["items"])]
    return value


def check(
    name: str, spec: Mapping[str, Any], example: Callable[..., Any], sent: list[httpx2.Request], result: object
) -> None:
    method, path, operation = operations(spec)[name.split("/")[0]]
    op = OPERATIONS[name]
    (request,) = sent
    assert request.method == method
    expected_path = "/proxy/network/integration" + re.sub(r"\{portIdx\}", "5", re.sub(r"\{\w+Id\}", ID, path))
    assert request.url.path == expected_path
    assert dict(request.url.params) == dict(op.query)
    request_schema = schema_of(operation, "request")
    if request_schema is None and op.sent == "example":
        assert request.content == b""
    else:
        expected = example(request_schema) if op.sent == "example" else op.sent
        assert json.loads(request.content) == expected
    response = answer(spec, operation, op, example)
    if response is None:
        assert result is None
    else:
        assert result is not None
        if isinstance(result, Page):
            assert len(result.data) == 1  # pyright: ignore[reportUnknownMemberType, reportUnknownArgumentType]


@pytest.mark.parametrize("name", sorted(OPERATIONS))
def test_sync(
    name: str,
    spec: Mapping[str, Any],
    example: Callable[..., Any],
    serve: Serve,
    sent: list[httpx2.Request],
) -> None:
    _, _, operation = operations(spec)[name.split("/")[0]]
    op = OPERATIONS[name]
    response = answer(spec, operation, op, example)
    request_schema = schema_of(operation, "request")
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(response)) as api:
        result = op.call(api, example(request_schema) if request_schema else None)
    check(name, spec, example, sent, result)
    assert sent[0].headers["X-API-KEY"] == "key"


@pytest.mark.anyio
@pytest.mark.parametrize("name", sorted(OPERATIONS))
async def test_async(
    name: str,
    spec: Mapping[str, Any],
    example: Callable[..., Any],
    serve: Serve,
    sent: list[httpx2.Request],
) -> None:
    _, _, operation = operations(spec)[name.split("/")[0]]
    op = OPERATIONS[name]
    response = answer(spec, operation, op, example)
    request_schema = schema_of(operation, "request")
    async with AsyncUniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(response)) as api:
        call = op.call(api, example(request_schema) if request_schema else None)
        assert inspect.isawaitable(call)
        result = await call
    check(name, spec, example, sent, result)


WRITES = sorted(name for name in OPERATIONS if not name.startswith("get"))


def test_the_writes_are_the_specs_writes(spec: Mapping[str, Any]) -> None:
    writes = {name.split("/")[0] for name in WRITES}
    assert writes == {name for name, (method, _, _) in operations(spec).items() if method != "GET"}
    assert len(writes) == 36


@pytest.mark.parametrize("name", sorted(set(OPERATIONS) - set(WRITES)))
def test_every_read_sends_one_get(
    name: str, spec: Mapping[str, Any], example: Callable[..., Any], serve: Serve, sent: list[httpx2.Request]
) -> None:
    _, _, operation = operations(spec)[name.split("/")[0]]
    response = answer(spec, operation, OPERATIONS[name], example)
    with UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=serve(response)) as api:
        OPERATIONS[name].call(api, None)
    assert [request.method for request in sent] == ["GET"]

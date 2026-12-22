import json
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any
from uuid import UUID

import httpx2
import pytest
from clientx.tools import list_tools

from siteline import ApiKey, AsyncUniFiNetwork, UniFiNetwork

SITE = UUID("6a2f4d1e-0000-4000-8000-000000000001")
ITEM = UUID("6a2f4d1e-0000-4000-8000-0000000000aa")
SAMPLES = Path(__file__).resolve().parent / "fixtures" / "live"

type Example = Callable[[Mapping[str, Any]], Any]

# Each updatable resource: its attribute, its path under the site, its
# update's operation ID, and a change to make.
RESOURCES = {
    "networks": ("networks", "updateNetwork", {"name": "IoT"}),
    "wifi": ("wifi/broadcasts", "updateWifiBroadcast", {"name": "Guest"}),
    "firewall_zones": ("firewall/zones", "updateFirewallZone", {"name": "IoT"}),
    "firewall_policies": ("firewall/policies", "updateFirewallPolicy", {"enabled": False}),
    "acl_rules": ("acl-rules", "updateAclRule", {"enabled": False}),
    "dns_policies": ("dns/policies", "updateDnsPolicy", {"enabled": False}),
    "traffic_lists": ("traffic-matching-lists", "updateTrafficMatchingList", {"name": "Blocked"}),
}


def sample(name: str) -> dict[str, Any]:
    return json.loads((SAMPLES / f"{name}.json").read_text())


class Console:
    """One resource: GET answers `current`, PUT echoes the body."""

    def __init__(self, current: dict[str, Any], answer: dict[str, Any] | None = None) -> None:
        self.current = current
        self.answer = answer
        self.sent: list[httpx2.Request] = []

    def transport(self) -> httpx2.MockTransport:
        def handler(request: httpx2.Request) -> httpx2.Response:
            self.sent.append(request)
            if request.method == "GET":
                return httpx2.Response(200, json=self.current)
            body = json.loads(request.content)
            return httpx2.Response(200, json=self.answer or {**self.current, **body})

        return httpx2.MockTransport(handler)

    @property
    def put(self) -> dict[str, Any]:
        (request,) = [request for request in self.sent if request.method == "PUT"]
        return json.loads(request.content)


def client(console: Console) -> UniFiNetwork:
    return UniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=console.transport())


def test_unknown_settings_survive_and_the_change_is_applied() -> None:
    network = sample("d_network")
    network["futureSetting"] = {"mode": "on"}  # a setting siteline doesn't know
    network["ipv4Configuration"]["futureOption"] = 7
    console = Console(network)
    edited = client(console).networks.edit(SITE, ITEM, {"vlan_id": 20})

    put = console.put
    assert put["vlanId"] == 20
    assert put["futureSetting"] == {"mode": "on"}
    assert put["ipv4Configuration"]["futureOption"] == 7
    # Every other setting is sent as it was.
    for key in ("name", "enabled", "management", "zoneId", "isolationEnabled"):
        assert put[key] == network[key]
    assert put["ipv4Configuration"]["hostIpAddress"] == network["ipv4Configuration"]["hostIpAddress"]
    # What only a response has, such as `id` and `metadata`, isn't sent.
    assert "id" not in put
    assert "metadata" not in put
    assert [request.method for request in console.sent] == ["GET", "PUT"]
    assert console.sent[1].url.path.endswith(f"/sites/{SITE}/networks/{ITEM}")
    assert edited.vlan_id == 20


def test_changes_take_the_api_names_too_and_merge_nested_objects() -> None:
    network = sample("d_network")
    console = Console(network)
    client(console).networks.edit(SITE, ITEM, {"vlanId": 30, "ipv4_configuration": {"prefix_length": 25}})
    put = console.put
    assert put["vlanId"] == 30
    assert put["ipv4Configuration"]["prefixLength"] == 25
    assert put["ipv4Configuration"]["hostIpAddress"] == network["ipv4Configuration"]["hostIpAddress"]


def test_a_passphrase_is_kept_unless_given() -> None:
    wifi = sample("d_wifi")
    console = Console(wifi)
    edited = client(console).wifi.edit(SITE, ITEM, {"name": "Guest"})
    assert console.put["securityConfiguration"]["passphrase"] == "REDACTED"
    assert console.put["name"] == "Guest"
    assert "REDACTED" not in repr(edited)

    console = Console(wifi)
    client(console).wifi.edit(SITE, ITEM, {"security_configuration": {"passphrase": "correct horse"}})
    assert console.put["securityConfiguration"]["passphrase"] == "correct horse"
    assert console.put["securityConfiguration"]["type"] == "WPA2_PERSONAL"


def test_a_masked_passphrase_is_refused() -> None:
    console = Console(sample("d_wifi"))
    with pytest.raises(ValueError, match="masked secret"):
        client(console).wifi.edit(SITE, ITEM, {"security_configuration": {"passphrase": "**********"}})
    assert [request.method for request in console.sent] == ["GET"]


def test_another_kind_of_object_replaces_the_current_one() -> None:
    console = Console(sample("d_wifi"))
    client(console).wifi.edit(SITE, ITEM, {"security_configuration": {"type": "OPEN"}})
    assert console.put["securityConfiguration"] == {"type": "OPEN"}


def test_an_unknown_name_is_refused_before_sending() -> None:
    console = Console(sample("d_network"))
    with pytest.raises(ValueError, match="No setting named `vlan`"):
        client(console).networks.edit(SITE, ITEM, {"vlan": 20})
    with pytest.raises(ValueError, match="No setting named `prefix` in `ipv4Configuration`"):
        client(console).networks.edit(SITE, ITEM, {"ipv4_configuration": {"prefix": 25}})
    with pytest.raises(ValueError, match="No changes"):
        client(console).networks.edit(SITE, ITEM, {})
    assert {request.method for request in console.sent} == {"GET"}


def test_an_invalid_result_is_refused_without_its_value() -> None:
    console = Console(sample("d_wifi"))
    with pytest.raises(ValueError, match="aren't valid") as caught:
        client(console).wifi.edit(SITE, ITEM, {"security_configuration": {"passphrase": ["secret-ish"]}})
    assert "secret-ish" not in str(caught.value)
    assert {request.method for request in console.sent} == {"GET"}


@pytest.mark.parametrize("attribute", sorted(RESOURCES))
def test_every_updatable_resource_edits(attribute: str, spec: dict[str, Any], example: Example) -> None:
    path, operation_id, change = RESOURCES[attribute]
    put = next(item["put"] for item in spec["paths"].values() if item.get("put", {}).get("operationId") == operation_id)
    current = example(put["requestBody"]["content"]["application/json"]["schema"])
    current |= {"id": str(ITEM), "futureSetting": True}
    answer = example(put["responses"]["200"]["content"]["application/json"]["schema"])
    console = Console(current, answer)
    getattr(client(console), attribute).edit(SITE, ITEM, change)
    (key, value), *_ = change.items()
    expected = {name: setting for name, setting in current.items() if name != "id"}
    assert console.put == {**expected, key: value}
    assert console.sent[0].url.path.endswith(f"/sites/{SITE}/{path}/{ITEM}")


@pytest.mark.anyio
@pytest.mark.parametrize("attribute", sorted(RESOURCES))
async def test_every_updatable_resource_edits_async(attribute: str, spec: dict[str, Any], example: Example) -> None:
    path, operation_id, change = RESOURCES[attribute]
    put = next(item["put"] for item in spec["paths"].values() if item.get("put", {}).get("operationId") == operation_id)
    current = example(put["requestBody"]["content"]["application/json"]["schema"]) | {"futureSetting": 1}
    answer = example(put["responses"]["200"]["content"]["application/json"]["schema"])
    console = Console(current, answer)
    async with AsyncUniFiNetwork.local("192.0.2.1", auth=ApiKey("key"), transport=console.transport()) as api:
        await getattr(api, attribute).edit(SITE, ITEM, change)
    (key, value), *_ = change.items()
    assert console.put == {**current, key: value}
    assert console.sent[1].url.path.endswith(f"/sites/{SITE}/{path}/{ITEM}")


def test_edit_is_the_tool_and_update_is_not() -> None:
    tools = {tool.name: tool for tool in list_tools(client(Console({})))}
    for attribute in RESOURCES:
        edit = tools[f"{attribute}_edit"]
        assert (edit.read_only, edit.destructive, edit.idempotent) == (False, True, True)
        assert f"{attribute}_update" not in tools
        assert edit.input_schema["required"][-1] == "changes"


def test_the_tool_returns_declared_fields_only_and_masks_secrets() -> None:
    wifi = sample("d_wifi")
    wifi["futureSecret"] = "hunter2"
    console = Console(wifi)
    tools = {tool.name: tool for tool in list_tools(client(console))}
    result = tools["wifi_edit"].call({"site_id": str(SITE), "wifi_id": str(ITEM), "changes": {"name": "Guest"}})
    text = json.dumps(result)
    assert "hunter2" not in text
    assert "futureSecret" not in text
    assert "REDACTED" not in text
    assert console.put["futureSecret"] == "hunter2"
    assert console.put["name"] == "Guest"


def test_the_tool_explains_a_bad_change() -> None:
    console = Console(sample("d_network"))
    tools = {tool.name: tool for tool in list_tools(client(console))}
    # ClientX passes a tool method's own error through: its message is
    # written for a model.
    with pytest.raises(ValueError, match="No setting named `vlan`"):
        tools["networks_edit"].call({"site_id": str(SITE), "network_id": str(ITEM), "changes": {"vlan": 20}})

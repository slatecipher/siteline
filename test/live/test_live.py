"""Read-only checks against a real console: every GET the API has.

Run with `make test-live`; see README.md. Each list, and each item's details
(one test per item), is fetched raw and typed, and the typed result dumped
back must equal what the console sent: a field siteline doesn't declare, or
one it decodes wrongly, fails here. Each item is also fetched through its
typed endpoint, such as `api.devices.get()`.
"""

import datetime as dt
from typing import Any
from uuid import UUID

import pytest
from clientx import StatusError
from pydantic import TypeAdapter

from siteline import UniFiNetwork
from siteline.network import api_error
from siteline.network import models as m
from siteline.network._edit import Edit
from siteline.network._resources.firewall import EDIT_POLICY, EDIT_ZONE
from siteline.network._resources.networks import EDIT_NETWORK
from siteline.network._resources.wifi import EDIT_WIFI
from siteline.network.models import REVEAL_SECRETS, ApiError, Page, SiteOverview

# Each list's path under the site, and its item type.
SITE_LISTS: dict[str, Any] = {
    "devices": m.AdoptedDeviceOverview,
    "device-tags": m.DeviceTag,
    "clients": m.ClientOverview,
    "networks": m.NetworkOverview,
    "wans": m.WanOverview,
    "wifi/broadcasts": m.WifiBroadcastOverview,
    "hotspot/guests": m.HotspotGuest,
    "hotspot/vouchers": m.HotspotVoucherDetails,
    "firewall/zones": m.FirewallZone,
    "firewall/policies": m.FirewallPolicy,
    "acl-rules": m.AclRule,
    "dns/policies": m.DnsPolicy,
    "traffic-matching-lists": m.TrafficMatchingList,
    "switching/lags": m.LagDetails,
    "switching/mc-lag-domains": m.McLagDomain,
    "switching/switch-stacks": m.SwitchStack,
    "vpn/servers": m.VpnServerOverview,
    "vpn/site-to-site-tunnels": m.SiteToSiteVpnTunnelOverview,
    "radius/profiles": m.RadiusProfileOverview,
}
GLOBAL_LISTS: dict[str, Any] = {
    "sites": m.SiteOverview,
    "pending-devices": m.PendingDevice,
    "countries": m.Country,
    "dpi/applications": m.DpiApplication,
    "dpi/categories": m.DpiCategory,
}


def normal(value: Any) -> Any:
    if isinstance(value, dict):
        return {key: normal(item) for key, item in value.items()}  # pyright: ignore[reportUnknownVariableType]
    if isinstance(value, list):
        return [normal(item) for item in value]  # pyright: ignore[reportUnknownVariableType]
    if isinstance(value, str) and len(value) > 18 and value[4] == "-" and value[10] == "T":
        whole, _, fraction = value.removesuffix("Z").partition(".")
        return dt.datetime.fromisoformat(f"{whole}.{(fraction + '000000')[:6]}+00:00")
    return value


def assert_round_trips(kind: Any, raw: Any) -> None:
    adapter = TypeAdapter(kind)
    dumped = adapter.dump_python(
        adapter.validate_python(raw), mode="json", exclude_unset=True, context={REVEAL_SECRETS: True}
    )
    assert normal(dumped) == normal(raw)


def assert_edits(edit: Edit, raw: dict[str, Any]) -> None:
    # The body `edit` would send, built from the real settings, is valid,
    # and holds every setting but the response-only ones. Nothing is sent.
    body = edit(raw, {"name": raw["name"]})
    assert body == {key: value for key, value in body.items() if key in raw}
    assert "id" not in body
    assert "metadata" not in body


def test_info(api: UniFiNetwork) -> None:
    raw = api.request("GET", "info").json()
    assert_round_trips(m.ApplicationInfo, raw)
    assert api.info.get().application_version


def test_the_default_site(site: SiteOverview) -> None:
    assert site.internal_reference == "default"


@pytest.mark.parametrize("path", sorted(GLOBAL_LISTS))
def test_global_lists(api: UniFiNetwork, path: str) -> None:
    raw = api.request("GET", path, params={"limit": 200}).json()
    assert_round_trips(Page[GLOBAL_LISTS[path]], raw)


@pytest.mark.parametrize("path", sorted(SITE_LISTS))
def test_site_lists(api: UniFiNetwork, site: SiteOverview, path: str) -> None:
    raw = api.request("GET", f"sites/{site.id}/{path}", params={"limit": 200}).json()
    assert_round_trips(Page[SITE_LISTS[path]], raw)


def test_typed_lists_and_counts(api: UniFiNetwork, site: SiteOverview) -> None:
    devices = api.devices.list(site.id)
    assert api.devices.list(site.id, limit=0).total_count == devices.total_count
    assert len(list(api.devices.iter(site.id))) == devices.total_count
    assert api.clients.list(site.id, limit=0).data == []


def test_device(api: UniFiNetwork, site: SiteOverview, device_id: UUID) -> None:
    raw = api.request("GET", f"sites/{site.id}/devices/{device_id}").json()
    assert_round_trips(m.AdoptedDeviceDetails, raw)
    assert api.devices.get(site.id, device_id).id == device_id


def test_device_statistics(api: UniFiNetwork, site: SiteOverview, device_id: UUID) -> None:
    raw = api.request("GET", f"sites/{site.id}/devices/{device_id}/statistics/latest").json()
    assert_round_trips(m.DeviceStatistics, raw)
    api.devices.statistics(site.id, device_id)


def test_client(api: UniFiNetwork, site: SiteOverview, client_id: UUID) -> None:
    raw = api.request("GET", f"sites/{site.id}/clients/{client_id}").json()
    assert_round_trips(m.ClientDetails, raw)
    assert api.clients.get(site.id, client_id).id == client_id


def test_network(api: UniFiNetwork, site: SiteOverview, network_id: UUID) -> None:
    raw = api.request("GET", f"sites/{site.id}/networks/{network_id}").json()
    assert_round_trips(m.NetworkDetails, raw)
    assert api.networks.get(site.id, network_id).id == network_id
    assert_edits(EDIT_NETWORK, raw)


def test_wifi(api: UniFiNetwork, site: SiteOverview, wifi_id: UUID) -> None:
    raw = api.request("GET", f"sites/{site.id}/wifi/broadcasts/{wifi_id}").json()
    assert_round_trips(m.WifiBroadcastDetails, raw)
    assert api.wifi.get(site.id, wifi_id).id == wifi_id
    assert_edits(EDIT_WIFI, raw)


def test_zone(api: UniFiNetwork, site: SiteOverview, zone_id: UUID) -> None:
    raw = api.request("GET", f"sites/{site.id}/firewall/zones/{zone_id}").json()
    assert_round_trips(m.FirewallZone, raw)
    assert api.firewall_zones.get(site.id, zone_id).id == zone_id
    assert_edits(EDIT_ZONE, raw)


def test_policy(api: UniFiNetwork, site: SiteOverview, policy_id: UUID) -> None:
    raw = api.request("GET", f"sites/{site.id}/firewall/policies/{policy_id}").json()
    assert_round_trips(m.FirewallPolicy, raw)
    assert api.firewall_policies.get(site.id, policy_id).id == policy_id
    assert_edits(EDIT_POLICY, raw)


def test_acl_rule_order(api: UniFiNetwork, site: SiteOverview) -> None:
    raw = api.request("GET", f"sites/{site.id}/acl-rules/ordering").json()
    assert_round_trips(m.AclRuleOrdering, raw)
    api.acl_rules.get_order(site.id)


def test_filters(api: UniFiNetwork, site: SiteOverview) -> None:
    from siteline.network.filters import field  # noqa: PLC0415

    online = api.devices.list(site.id, filter=field("state").in_("ONLINE", "OFFLINE"), limit=0)
    assert online.total_count <= api.devices.list(site.id, limit=0).total_count


def test_errors_decode(api: UniFiNetwork, site: SiteOverview) -> None:
    with pytest.raises(StatusError) as caught:
        api.devices.get(site.id, site.id)  # a site's ID is no device's
    assert isinstance(api_error(caught.value), ApiError)

"""The models: samples round-trip, secrets stay hidden, unions stay open."""

import datetime as dt
import importlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

import pytest
from pydantic import SecretStr, TypeAdapter

import siteline
from siteline._model_base import MASK, Redacted
from siteline.network import api_error
from siteline.network import models as m
from siteline.network.models import REVEAL_SECRETS, Page
from siteline.network.models._errors import ERROR_MODEL

ROOT = Path(__file__).resolve().parent.parent
SAMPLES = Path(__file__).resolve().parent / "fixtures" / "live"

# Each live sample, by file name, and the type siteline decodes it as.
SAMPLE_TYPES: dict[str, Any] = {
    "d_client": m.ClientDetails,
    "d_device": m.AdoptedDeviceDetails,
    "d_device_stats": m.DeviceStatistics,
    "d_network": m.NetworkDetails,
    "d_network_refs": ERROR_MODEL,  # the console answered 500
    "d_policy": m.FirewallPolicy,
    "d_policy_ordering": m.FirewallPolicyOrdering,
    "d_wifi": m.WifiBroadcastDetails,
    "d_zone": m.FirewallZone,
    "err_404": ERROR_MODEL,
    "err_filter": ERROR_MODEL,
    "err_uuid": ERROR_MODEL,
    "err_limit": Page[m.AdoptedDeviceOverview],  # limit=500, answered capped
    "f_and": Page[m.AdoptedDeviceOverview],
    "f_like": Page[m.AdoptedDeviceOverview],
    "g_countries": Page[m.Country],
    "g_dpi_applications": Page[m.DpiApplication],
    "g_dpi_categories": Page[m.DpiCategory],
    "g_pending-devices": Page[m.PendingDevice],
    "info": m.ApplicationInfo,
    "s_acl-rules": Page[m.AclRule],
    "s_acl-rules_ordering": m.AclRuleOrdering,
    "s_clients": Page[m.ClientOverview],
    "s_device-tags": Page[m.DeviceTag],
    "s_devices": Page[m.AdoptedDeviceOverview],
    "s_dns_policies": Page[m.DnsPolicy],
    "s_firewall_policies": Page[m.FirewallPolicy],
    "s_firewall_policies_ordering": ERROR_MODEL,  # 400: it needs the zones
    "s_firewall_zones": Page[m.FirewallZone],
    "s_hotspot_guests": Page[m.HotspotGuest],
    "s_hotspot_vouchers": Page[m.HotspotVoucherDetails],
    "s_networks": Page[m.NetworkOverview],
    "s_radius_profiles": Page[m.RadiusProfileOverview],
    "s_switching_lags": Page[m.LagDetails],
    "s_switching_mc-lag-domains": Page[m.McLagDomain],
    "s_switching_switch-stacks": Page[m.SwitchStack],
    "s_traffic-matching-lists": Page[m.TrafficMatchingList],
    "s_vpn_servers": Page[m.VpnServerOverview],
    "s_vpn_site-to-site-tunnels": Page[m.SiteToSiteVpnTunnelOverview],
    "s_wans": Page[m.WanOverview],
    "s_wifi_broadcasts": Page[m.WifiBroadcastOverview],
    "sites": Page[m.SiteOverview],
    # Round 2: every device (gateway, PoE switch, access points), wired and
    # wireless clients, every network, WiFi network and zone, and a firewall
    # policy of each action, filter and origin.
    "round2/clients_all": Page[m.ClientOverview],
    "round2/devices_all": Page[m.AdoptedDeviceOverview],
    "round2/networks_all": Page[m.NetworkOverview],
    "round2/policies_all": Page[m.FirewallPolicy],
    "round2/wifi_all": Page[m.WifiBroadcastOverview],
    "round2/zones_all": Page[m.FirewallZone],
}
ROUND2_DETAILS = {
    "d_client_": m.ClientDetails,
    "d_device_stats_": m.DeviceStatistics,
    "d_device_": m.AdoptedDeviceDetails,
    "d_network_": m.NetworkDetails,
    "d_policy_": m.FirewallPolicy,
    "d_wifi_": m.WifiBroadcastDetails,
    "d_zone_": m.FirewallZone,
}
for _path in sorted((Path(__file__).resolve().parent / "fixtures" / "live" / "round2").glob("d_*.json")):
    _prefix = next(prefix for prefix in ROUND2_DETAILS if _path.stem.startswith(prefix))
    SAMPLE_TYPES[f"round2/{_path.stem}"] = ROUND2_DETAILS[_prefix]


def normal(value: Any) -> Any:
    """`value` with timestamps as datetimes, to the microsecond, as Python's."""
    if isinstance(value, dict):
        return {key: normal(item) for key, item in value.items()}  # pyright: ignore[reportUnknownVariableType]
    if isinstance(value, list):
        return [normal(item) for item in value]  # pyright: ignore[reportUnknownVariableType]
    if isinstance(value, str) and len(value) > 18 and value[4] == "-" and value[10] == "T":
        whole, _, fraction = value.removesuffix("Z").partition(".")
        return dt.datetime.fromisoformat(f"{whole}.{(fraction + '000000')[:6]}+00:00")
    return value


def round_trip(kind: Any, data: Any) -> Any:
    adapter = TypeAdapter(kind)
    decoded = adapter.validate_python(data)
    return adapter.dump_python(decoded, mode="json", exclude_unset=True, context={REVEAL_SECRETS: True})


def test_every_sample_has_a_type() -> None:
    # Site Manager's samples are checked in test_site_manager.py.
    found = {
        path.relative_to(SAMPLES).with_suffix("").as_posix()
        for path in SAMPLES.rglob("*.json")
        if "site_manager" not in path.parts
    }
    assert found == set(SAMPLE_TYPES)


@pytest.mark.parametrize("name", sorted(SAMPLE_TYPES))
def test_samples_round_trip_with_nothing_lost(name: str) -> None:
    # Models drop fields they don't declare, so a field the console sends
    # that siteline doesn't know shows up here as a difference.
    data = json.loads((SAMPLES / f"{name}.json").read_text())
    assert normal(round_trip(SAMPLE_TYPES[name], data)) == normal(data)


def test_an_undeclared_field_fails_the_round_trip() -> None:
    data = json.loads((SAMPLES / "d_device.json").read_text())
    data["newSetting"] = "on"
    assert normal(round_trip(m.AdoptedDeviceDetails, data)) != normal(data)


def test_undeclared_fields_are_dropped_so_they_never_reach_a_tool() -> None:
    data = json.loads((SAMPLES / "d_wifi.json").read_text())
    data["securityConfiguration"]["newSecret"] = "hunter2"
    wifi = TypeAdapter(m.WifiBroadcastDetails).validate_python(data)
    assert "hunter2" not in TypeAdapter(m.WifiBroadcastDetails).dump_json(wifi).decode()


def test_secrets_are_hidden_unless_revealed() -> None:
    data = json.loads((SAMPLES / "d_wifi.json").read_text())
    data["securityConfiguration"]["passphrase"] = "correct horse"
    wifi = TypeAdapter(m.WifiBroadcastDetails).validate_python(data)
    security = wifi.security_configuration
    assert isinstance(security.passphrase, SecretStr)  # pyright: ignore[reportAttributeAccessIssue, reportUnknownMemberType]
    assert "correct horse" not in repr(wifi)
    assert "correct horse" not in TypeAdapter(m.WifiBroadcastDetails).dump_json(wifi).decode()
    revealed = TypeAdapter(m.WifiBroadcastDetails).dump_json(wifi, context={REVEAL_SECRETS: True})
    assert "correct horse" in revealed.decode()


@pytest.mark.parametrize("value", [40.1, 0, "", {"network": ["admin"]}, {}])
def test_redacted_values_are_always_masked(value: object) -> None:
    adapter: TypeAdapter[Redacted[object]] = TypeAdapter(Redacted[object])
    redacted = adapter.validate_python(value)
    assert redacted.get_secret_value() == value
    # Even an empty value, which pydantic's `Secret` dumps as "", and even
    # with `REVEAL_SECRETS`, which only `Secret` answers to.
    assert adapter.dump_python(redacted, mode="json") == MASK
    assert adapter.dump_python(redacted, mode="json", context={REVEAL_SECRETS: True}) == MASK
    assert adapter.json_schema(mode="serialization")["type"] == "string"


def test_an_unknown_variant_decodes_to_its_other_model() -> None:
    rule = TypeAdapter(m.AclRule).validate_python(
        {"type": "IPV6", "id": "6a2f4d1e-0000-4000-8000-000000000001", "name": "x", "enabled": True,
         "action": "BLOCK", "index": 0, "metadata": {"origin": "USER_DEFINED"}}
    )  # fmt: skip
    assert isinstance(rule, m.OtherAclRule)
    assert rule.type == "IPV6"


def test_an_unknown_enum_value_is_kept() -> None:
    data = json.loads((SAMPLES / "d_device.json").read_text())
    data["state"] = "LEVITATING"
    assert TypeAdapter(m.AdoptedDeviceDetails).validate_python(data).state == "LEVITATING"


def test_a_variant_built_in_code_sends_its_tag() -> None:
    network = m.UnmanagedNetworkCreateUpdate(name="IoT", enabled=True, vlan_id=20)
    assert network.model_dump(mode="json", exclude_unset=True) == {
        "management": "UNMANAGED",
        "name": "IoT",
        "enabled": True,
        "vlanId": 20,
    }


def test_a_variant_sends_a_camel_case_tag() -> None:
    # `_tags` must hold Python names: `model_fields_set` has `ip_version`,
    # not `ipVersion`, and `exclude_unset` drops whatever it doesn't hold.
    scope = m.FirewallPolicyIpv4ProtocolScope()
    assert scope.model_dump(mode="json", exclude_unset=True) == {"ipVersion": "IPV4"}


def test_fields_take_python_or_api_names() -> None:
    assert m.UnmanagedNetworkCreateUpdate(name="a", enabled=True, vlanId=3).vlan_id == 3  # pyright: ignore[reportCallIssue]


@pytest.mark.parametrize(
    ("name", "kind"),
    [("err_404", m.ApiError), ("err_filter", m.ApiError), ("err_uuid", m.ApiError), ("d_network_refs", m.ApiError)],
)
def test_error_samples_decode_to_api_errors(name: str, kind: type) -> None:
    body = TypeAdapter(ERROR_MODEL).validate_python(json.loads((SAMPLES / f"{name}.json").read_text()))
    assert isinstance(body, kind)


def test_the_three_error_shapes() -> None:
    adapter = TypeAdapter(ERROR_MODEL)
    console = adapter.validate_python({"error": {"code": 401, "message": "Unauthorized"}})
    assert console == m.ConsoleError(error=m.ConsoleErrorDetail(code=401, message="Unauthorized"))
    connector = adapter.validate_python(
        {"code": "RATE_LIMITED", "httpStatusCode": 429, "message": "Too many", "traceId": "t"}
    )
    assert isinstance(connector, m.ConnectorError)
    assert connector.http_status_code == 429


MARK = "Don't edit: `scripts/gen_models.py` writes this module"


@pytest.mark.parametrize("api", ["network", "protect"])
def test_the_models_are_what_the_script_generates(api: str, tmp_path: Path) -> None:
    # The committed modules are the script's output, formatted: a hand edit,
    # or a script change not run, fails here. `make models` regenerates them.
    folder = ROOT / "src" / "siteline" / api / "models"
    script = str(ROOT / "scripts" / "gen_models.py")
    subprocess.run([sys.executable, script, "--api", api, "--output", str(tmp_path)], check=True)
    generated = sorted(path.name for path in tmp_path.glob("*.py"))
    assert generated == sorted(path.name for path in folder.glob("_*.py") if MARK in path.read_text())
    for name in generated:
        formatted = subprocess.run(
            [sys.executable, "-m", "ruff", "format", "--stdin-filename", str(folder / name), "-"],
            input=(tmp_path / name).read_text(), check=True, capture_output=True, text=True, cwd=ROOT,
        ).stdout  # fmt: skip
        assert formatted == (folder / name).read_text(), f"Run `make models`: {name} differs."


@pytest.mark.parametrize("api", ["network", "protect"])
def test_siteline_models_exports_every_generated_model(api: str) -> None:
    folder = ROOT / "src" / "siteline" / api / "models"
    package = importlib.import_module(f"siteline.{api}.models")
    for path in folder.glob("_*.py"):
        if MARK in path.read_text():
            module = importlib.import_module(f"siteline.{api}.models.{path.stem}")
            missing = set(module.__all__) - set(package.__all__)
            assert not missing, f"Import {path.stem} in siteline/{api}/models/__init__.py."


def test_api_error_ignores_other_bodies() -> None:
    import httpx2  # noqa: PLC0415
    from clientx import StatusError  # noqa: PLC0415

    request = httpx2.Request("GET", "https://192.0.2.1/")
    response = httpx2.Response(502, request=request, text="<html>")
    assert api_error(StatusError("bad", request=request, response=response, body="<html>")) is None


@pytest.mark.parametrize("name", sorted(SAMPLE_TYPES))
def test_samples_match_their_json_schema_as_tools_see_it(name: str) -> None:
    # MCP clients check a tool's result against its output schema, which
    # ClientX writes with Python names. A union's fallback must not match
    # what a known variant does, or the schema's `oneOf` fails.
    import jsonschema  # noqa: PLC0415

    adapter = TypeAdapter(SAMPLE_TYPES[name])
    result = adapter.dump_python(adapter.validate_python(json.loads((SAMPLES / f"{name}.json").read_text())),
                                 mode="json", by_alias=False)  # fmt: skip
    schema = adapter.json_schema(mode="serialization", by_alias=False)
    jsonschema.validate(result, schema)


def test_an_unknown_variant_matches_the_json_schema() -> None:
    import jsonschema  # noqa: PLC0415

    adapter = TypeAdapter(m.UserOrDerivedOrOrchestratedEntityMetadata)
    schema = adapter.json_schema(mode="serialization", by_alias=False)
    jsonschema.validate(adapter.dump_python(adapter.validate_python({"origin": "NEW"}), mode="json"), schema)
    jsonschema.validate({"origin": "USER_DEFINED"}, schema)  # one variant, not the fallback too


JSON_TYPES = {"integer": int, "string": str}


def literal_values(annotation: Any) -> list[Any]:
    """Return the values of every `Literal` inside a field's annotation."""
    import typing  # noqa: PLC0415

    if typing.get_origin(annotation) is typing.Literal:
        return list(typing.get_args(annotation))
    return [value for argument in typing.get_args(annotation) for value in literal_values(argument)]


def test_literals_match_declared_types(spec: dict[str, Any]) -> None:
    # The spec declares PoE's `type` an integer with the enum `["1", ...]`;
    # the console sends `2`. Every `Literal` must hold the declared type.
    import importlib.util  # noqa: PLC0415

    loader = importlib.util.spec_from_file_location("gen_models", ROOT / "scripts" / "gen_models.py")
    assert loader is not None
    assert loader.loader is not None
    gen = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(gen)
    writer = gen.Writer(spec)
    checked = 0
    for title in writer.reached:
        cls = getattr(m, writer.name(title), None)
        if cls is None or not hasattr(cls, "model_fields"):
            continue
        properties, _ = writer.flatten(writer.schemas[title])
        for api_name, schema in properties.items():
            schema = schema.get("items", schema)
            kind = JSON_TYPES.get(schema.get("type", ""))
            if "enum" not in schema or kind is None:
                continue
            values = literal_values(cls.model_fields[gen.field_name(api_name)].annotation)
            assert values, (title, api_name)
            assert all(type(value) is kind for value in values), (title, api_name, values)
            checked += 1
    assert checked > 50
    assert (
        m.PortPoeOverview.model_validate({"enabled": True, "standard": "802.3at", "state": "UP", "type": 2}).type == 2
    )


def test_network_versions_names_the_spec(spec: dict[str, Any]) -> None:
    # The release siteline says it was modeled on is the spec's own.
    assert siteline.NETWORK_VERSIONS["network"] == spec["info"]["version"]

"""Write the generated models of siteline's APIs, such as Network's.

A stopgap. `clientx generate` can't produce models siteline can ship yet. It
drops every discriminated union's variant fields, closes response enums, and
writes output that doesn't import. This script does the part siteline needs,
for UniFi's specs, and should be retired once ClientX's generator covers these
issues:

- ClientX #286: unions, with an open fallback.
- ClientX #287: open enums in responses.
- ClientX #283: output that imports.
- ClientX #293: unit words in field names, builtins.
- ClientX #299: float enums.
- ClientX #288: an enum's values take the declared `type`, so PoE's
  `integer` enum of `"1"` to `"4"` is `Literal[1, 2, 3, 4]`.
- ClientX #278: the fallback's tag excludes the known ones, or MCP rejects
  every tool result with a union.

Each API is an `Api` in `APIS`: its spec, its package, and the choices its
models need, such as renames and the fields to redact. The rest goes by the
spec's shapes, never by the API, so a new UniFi spec needs only an entry.

What it writes, for each schema an operation reaches:

- An object schema, or an `allOf` of them: a class with every field
  flattened in, so a variant has its base's fields as well as its own.
- A schema with a `discriminator`, or a `oneOf` or `anyOf` of objects that
  each have a `const` tag in the same field: a `type` alias of its variants,
  each tagged, with a callable discriminator that sends an unknown tag to an
  `Other...` model holding the common fields, so a variant a newer release
  adds decodes instead of failing.
- Any other `oneOf` or `anyOf` of objects: a `type` alias of the union.
- A named string, number or `const`, such as Protect's `cameraId`: no class,
  as it's written where it's used, with its description.
- Enums are open (`Literal[...] | str`, or `| int`), as most schemas are
  both sent and received; so are unions of `const`s. A `const` field is a
  `Literal` that defaults to its value, and is always sent. Passwords and
  passphrases are `Secret`, and the fields an API names `Redacted`.
- An object written inline, such as a request body or a field's object,
  if the API allows it: a class named for its operation's summary, or its
  owner and field, such as `CameraOsdSettings`.

Each model goes in its area's module, `models/_devices.py` and the like,
named as in `_resources/`, or in `models/_common.py` if two areas reach it.
`_common.py` never imports an area's module, as whatever a shared model
reaches is shared too. `models/_index.py` names each model's module, so the
package imports one only when a name in it is first used.

Network's list pages aren't written: the resources use `Page[T]`
(`models/_page.py`). Error bodies are hand-written too (`models/_errors.py`).

Run it with `make models`, which formats the result. `test/test_models.py`
fails while the committed modules differ from what this writes. To try a
spec siteline has no entry for, give `--spec`, `--package` and `--output`.
"""

import argparse
import io
import json
import keyword
import re
import tokenize
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, cast

ROOT = Path(__file__).resolve().parent.parent
COMMON = "common"

type Schema = dict[str, Any]


@dataclass(frozen=True)
class Api:
    """One API's spec, and the choices its models need that it can't say."""

    spec: Path
    package: str  # such as `siteline.network.models`
    title: str  # such as `UniFi Network API`, for module docstrings
    # The spec's tag -> the module of `_resources/` its endpoints are in, and
    # so the `models/_<area>.py` its models are in. Empty: the tag, in
    # snake_case.
    areas: dict[str, str] = field(default_factory=dict[str, str])
    # A tag whose endpoints go in more than one area, by a part of the path;
    # `""` is the rest.
    area_paths: dict[str, dict[str, str]] = field(default_factory=dict[str, dict[str, str]])
    # Areas that hold a model only if no other area reaches it, such as
    # Protect's WebSocket messages, which carry every device.
    secondary_areas: frozenset[str] = frozenset()
    # Class names that read better than the spec's titles, or than the names
    # given to inline schemas.
    renames: dict[str, str] = field(default_factory=dict[str, str])
    # Spec schemas that repeat another's properties: references use the other.
    same_as: dict[str, str] = field(default_factory=dict[str, str])
    # Fields real answers have that the spec leaves out, by schema title.
    missing_fields: dict[str, dict[str, Schema]] = field(default_factory=dict[str, dict[str, Schema]])
    # Docstrings for models whose spec description is missing or is their
    # title, where it matters: a request body's model's docstring is also its
    # AI tool argument's description, as ClientX prefers it to `Args`.
    descriptions: dict[str, str] = field(default_factory=dict[str, str])
    # Field descriptions the spec leaves out, by schema title and API name.
    field_descriptions: dict[tuple[str, str], str] = field(default_factory=dict[tuple[str, str], str])
    # Schemas written by hand, such as the error body.
    hand_written: frozenset[str] = frozenset()
    # A schema with all of these properties is a list page, which the
    # resources replace with `Page[T]`.
    page_fields: tuple[str, ...] = ()
    # Personal or sensitive fields the API sends, by schema title (or a
    # generated class name) and API name: `Redacted`, masked in every dump.
    redacted: frozenset[tuple[str, str]] = frozenset()
    # Whether an object written inline gets a class, rather than `dict[str,
    # Any]`. Network's inline objects predate this, and changing them changes
    # its public models.
    inline_objects: bool = True

    @property
    def output(self) -> Path:
        """The package's folder, such as `src/siteline/network/models`."""
        return ROOT / "src" / Path(*self.package.split("."))


NETWORK = Api(
    spec=ROOT / "spec" / "network.json",
    package="siteline.network.models",
    title="UniFi Network API",
    areas={
        "Access Control (ACL Rules)": "acl",
        "Application Info": "info",
        "Clients": "clients",
        "DNS Policies": "dns",
        "Firewall": "firewall",
        "Hotspot": "hotspot",
        "Networks": "networks",
        "Sites": "sites",
        "Switching": "switching",
        "Traffic Matching Lists": "traffic_lists",
        "UniFi Devices": "devices",
        "WiFi Broadcasts": "wifi",
    },
    # The spec's catch-all.
    area_paths={"Supporting Resources": {"/vpn/": "vpn", "": "reference"}},
    renames={
        "Latest statistics for a device": "DeviceStatistics",
        "Latest statistics for wireless radio": "RadioStatistics",
        "Device pending adoption": "PendingDevice",
        "IntegrationDeviceAdoptionRequestDto": "DeviceAdoptionRequest",
        "IntegrationVoucherCreationResultDto": "VoucherCreationResult",
        "IntegrationFirewallPolicyOrderingDto": "FirewallPolicyOrdering",
        "Country Definition": "Country",
        "IP Address selector": "SingleIpAddressSelector",
        "Create or update DNS policy": "DnsPolicyCreateUpdate",
        "Create or update firewall policy": "FirewallPolicyCreateUpdate",
        "Create or update firewall zone": "FirewallZoneCreateUpdate",
        "Create or update Network": "NetworkCreateUpdate",
        "Create or update traffic matching list": "TrafficMatchingListCreateUpdate",
        "Wifi broadcast create or update": "WifiBroadcastCreateUpdate",
        "Patch firewall policy": "FirewallPolicyPatch",
        "Latest statistics for a device uplink interface": "DeviceUplinkStatistics",
        "Latest statistics for device interfaces": "DeviceInterfaceStatistics",
        "Integration blackout schedule configuration": "BlackoutScheduleConfiguration",
        "Wifi security configuration detailObject": "WifiSecurityConfigurationDetail",
    },
    same_as={"ACL ruleObject": "ACL rule"},
    # Real consoles send it (Network 11.1.61): added, so it's typed.
    missing_fields={
        "System defined entity metadata": {
            "configurable": {"type": "boolean", "description": "Whether an admin can change it."}
        },
    },
    descriptions={
        "FirewallZoneCreateUpdate": "A firewall zone's name and the IDs of its networks.",
        "FirewallPolicyCreateUpdate": (
            "A firewall policy's settings: its source and destination zones, action, matching and schedule."
        ),
        "FirewallPolicyOrdering": (
            "The order of the user-defined firewall policies between two zones, by ID: those before the "
            "predefined policies, and those after. The first policy that matches decides."
        ),
        "AclRuleOrdering": "The order of the user-defined ACL rules, by ID. The first rule that matches decides.",
    },
    field_descriptions={
        ("Port PoE overview", "type"): (
            "The IEEE PoE type the port can supply, which sets its power budget: 1 is 802.3af PoE (up to 15.4 W at "
            "the port, 12.95 W at the device, classes 0 to 3), 2 is 802.3at PoE+ (30 W, 25.5 W at the device, class "
            "4), 3 is 802.3bt PoE++ (60 W, 51 W at the device, classes 5 and 6), and 4 is 802.3bt high-power PoE++ "
            "(90 W, 71.3 W at the device, classes 7 and 8)."
        ),
        ("IntegrationWifiBasicDataRateConfigurationDto", "2.4"): (
            "The 2.4 GHz band's lowest data rate clients must support, in kbps: 6000 is 6 Mbps."
        ),
        ("IntegrationWifiBasicDataRateConfigurationDto", "5"): (
            "The 5 GHz band's lowest data rate clients must support, in kbps: 6000 is 6 Mbps."
        ),
    },
    hand_written=frozenset({"Error Message"}),
    page_fields=("data", "totalCount"),
    inline_objects=False,
)

PROTECT = Api(
    spec=ROOT / "spec" / "protect.json",
    package="siteline.protect.models",
    title="UniFi Protect API",
    areas={
        "Information about application": "info",
        "Camera information & management": "cameras",
        "Camera PTZ control & management": "cameras",
        "Light information & management": "lights",
        "Sensor information & management": "sensors",
        "Siren information & management": "sirens",
        "Speaker information & management": "speakers",
        "Relay information & management": "relays",
        "Alarm hub information & management": "alarm_hubs",
        "Fob information & management": "fobs",
        "Bridge information & management": "bridges",
        "Link station information & management": "link_stations",
        "Chime information & management": "chimes",
        "Viewer information & management": "viewers",
        "Live view management": "live_views",
        "NVR information & management": "nvrs",
        "Arm profile management": "arm_profiles",
        "Alarm manager integration": "arm_profiles",
        "Device asset file management": "files",
        "Protect User information": "users",
        "UniFi Identity User information": "users",
        "Point of sale event ingestion": "pos",
        "WebSocket updates": "subscriptions",
    },
    # The messages carry every device and event: a model goes there only if
    # no endpoint reaches it.
    secondary_areas=frozenset({"subscriptions"}),
    renames={
        "ulpUser": "IdentityUser",
        "integrationExternalArmProfileEvent": "ExternalArmProfileChange",
        "DeviceEventVariant1": "DeviceChange",
        "DeviceEventVariant2": "DevicesChange",
        "ModelUpdateEventVariant2": "EventChange",
        "GetApplicationInformationResponse": "ApplicationInfo",
        # Each day of an arm schedule is written out alike, so one class
        # serves all seven, named for the first, Friday, until renamed here.
        # A nested class is named for its renamed owner.
        "ExternalArmProfileScheduleFri": "ArmDay",
        "ArmDayIntervalsEntries": "ArmInterval",
        "ArmIntervalEnd": "ArmTime",
        "ExternalArmProfileRequestScheduleFri": "ArmDayRequest",
        "ArmDayRequestIntervals": "ArmDayIntervalsRequest",
        "ArmDayIntervalsRequestEntries": "ArmIntervalRequest",
        "ArmIntervalRequestStart": "ArmTimeRequest",
        "ArmIntervalRequestEnd": "ArmIntervalEnd",
        "ArmIntervalEndVariant2": "ArmEndOfDay",
        "IntegrationExternalProfileScheduleFri": "IntegrationExternalProfileDay",
        "PatchAlarmHubSettingsRequest": "AlarmHubPatch",
        "PatchBridgeSettingsRequest": "BridgePatch",
        "PatchCameraSettingsRequest": "CameraPatch",
        "PatchChimeSettingsRequest": "ChimePatch",
        "PatchFobSettingsRequest": "FobPatch",
        "PatchLightSettingsRequest": "LightPatch",
        "PatchLinkStationSettingsRequest": "LinkStationPatch",
        "PatchRelaySettingsRequest": "RelayPatch",
        "PatchSensorSettingsRequest": "SensorPatch",
        "PatchSirenSettingsRequest": "SirenPatch",
        "PatchSpeakerSettingsRequest": "SpeakerPatch",
        "PatchViewerSettingsRequest": "ViewerPatch",
        "PatchLiveViewConfigurationRequest": "LiveViewPatch",
        "CreateLiveViewRequest": "LiveViewCreate",
        "CreateRTSPSStreamsForCameraRequest": "RtspsStreamsCreate",
        "CreateArmProfileRequest": "ArmProfileCreate",
        "UpdateArmProfileRequest": "ArmProfileUpdate",
        "SetCurrentArmProfileRequest": "ArmProfileSelection",
        "TriggerAlarmHubOutputRequest": "AlarmHubOutputTrigger",
        "ActivateRelayOutputRequest": "RelayOutputActivation",
        "PlaySirenRequest": "SirenPlay",
        "TestSirenSoundRequest": "SirenSoundTest",
        "TestSpeakerSoundRequest": "SpeakerSoundTest",
    },
    hand_written=frozenset({"genericError", "idRequiredError"}),
    redacted=frozenset(
        {
            *(
                (schema, name)
                for schema in ("user", "ulpUser")
                for name in ("name", "firstName", "lastName", "fullName", "email")
            ),
            # Whoever has one of these URLs can watch the camera, or talk.
            *(
                (schema, quality)
                for schema in ("createdRtspsStreams", "existingRtspsStreams")
                for quality in ("high", "medium", "low", "package")
            ),
            ("talkbackSession", "url"),
        }
    ),
)

APIS = {"network": NETWORK, "protect": PROTECT}

# In every module the script writes, and no other: how `main` finds them.
MARK = "Don't edit: `scripts/gen_models.py` writes this module (`make models`)."

# What each name the models use is imported from.
IMPORTS = {
    "datetime": ["date", "datetime"],
    "typing": ["Annotated", "Any", "ClassVar", "Literal"],
    "uuid": ["UUID"],
    "pydantic": ["Discriminator", "Field", "Tag"],
    "siteline._model_base": ["ApiModel", "Redacted", "Secret", "tag_of"],
}

# Words in the spec's titles, and how a class name spells them.
WORDS = {
    "ACL": "Acl",
    "DNS": "Dns",
    "IP": "Ip",
    "IPv4": "Ipv4",
    "IPv6": "Ipv6",
    "MAC": "Mac",
    "VPN": "Vpn",
    "WAN": "Wan",
    "LAG": "Lag",
    "DHCP": "Dhcp",
    "NAT": "Nat",
    "PXE": "Pxe",
    "DPI": "Dpi",
    "mDNS": "Mdns",
    "WiFi": "Wifi",
    "NAS": "Nas",
    "ID": "Id",
    "IDs": "Ids",
    "PoE": "Poe",
    "UniFi": "Unifi",
    "IPsec": "Ipsec",
    "OpenVPN": "OpenVpn",
    "L2TP": "L2tp",
    "PPTP": "Pptp",
    "RADIUS": "Radius",
    "API": "Api",
}
# Unit and brand words inside camelCase names, kept whole in snake_case.
FIELD_WORDS = {"MHz": "Mhz", "GHz": "Ghz", "MBytes": "Mbytes", "PoE": "Poe", "WiFi": "Wifi", "UniFi": "Unifi"}
SECRETS = {"passphrase", "password"}
# Symbols that make up a whole name, in words.
SYMBOLS = {"+": "plus", "-": "minus"}
BUILTINS = {"bytes", "property", "filter", "format", "type_", "list", "dict", "str", "int"}


def class_name(title: str, renames: dict[str, str]) -> str:
    """Return a schema's class name, from its title."""
    if title in renames:
        return renames[title]
    if title.startswith("Integration") and title.endswith("Dto"):
        return title.removeprefix("Integration").removesuffix("Dto")
    words = re.split(r"[\s\-/()&,.:']+", title)
    return "".join(WORDS.get(word, word[:1].upper() + word[1:]) for word in words if word)


def field_name(api_name: str) -> str:
    """Return a property's field name: snake_case, units whole, no builtin."""
    if re.fullmatch(r"[\d.]+", api_name):  # a frequency band in GHz, such as `2.4`
        return "ghz_" + api_name.replace(".", "_")
    name = api_name
    for word, spelled in FIELD_WORDS.items():
        name = name.replace(word, spelled)
    name = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "_", name).lower()
    # Not an identifier, such as Protect's connector terminals, `+` and `-`,
    # or its `12v` connector.
    name = SYMBOLS.get(name) or re.sub(r"\W+", "_", name).strip("_") or "field"
    if name[0].isdigit():
        name = "n" + name
    if keyword.iskeyword(name) or name in BUILTINS:
        name += "_"
    return name


def pascal(text: str) -> str:
    """Spell a name or tag in a class name: `DO_NOT_DISTURB`, `DoNotDisturb`."""
    words = re.split(r"[^A-Za-z0-9]+", re.sub(r"(?<=[a-z0-9])(?=[A-Z])", " ", str(text)))
    return "".join(word[:1].upper() + word[1:].lower() for word in words if word)


def enum_values(schema: Schema) -> list[Any]:
    """Return an enum's values as the schema's declared `type` says.

    The spec contradicts itself in places: PoE's `type` is an `integer` whose
    `enum` is `["1", "2", "3", "4"]`, and the console sends `2`. The declared
    type wins.
    """
    values: list[Any] = schema["enum"]
    kind = schema.get("type")
    if kind == "integer":
        return [int(value) for value in values]
    if kind == "string":
        return [str(value) for value in values]
    return values


def literal(values: list[Any]) -> str:
    """Return an open `Literal` of `values`: `| str`, `| int` or `float`."""
    values = [int(value) if isinstance(value, float) and value.is_integer() else value for value in values]
    if all(isinstance(value, str) for value in values):
        return f"Literal[{', '.join(json.dumps(value) for value in values)}] | str"
    if all(isinstance(value, int) and not isinstance(value, bool) for value in values):
        return f"Literal[{', '.join(str(value) for value in values)}] | int"
    return "float"


def alias_of(api_name: str) -> str:
    """Return `alias="..."`, and a comma, if a field's name isn't the API's."""
    return "" if field_name(api_name) == api_name else f"alias={json.dumps(api_name)}, "


# How a docstring spells the words a class name writes in title case.
DOC_WORDS = {
    word.lower(): word
    for word in (
        "AAAA ACL API CNAME DHCP DNS DPI DTIM GHz ICMP ID IDs IID IP IPsec IPv4 IPv6 IoT L2TP LAG LAN MAC MC MHz MX "
        "NAS PoE RADIUS SAE SFP SRV SSID STP TCP TXT UDP UniFi VLAN VPN WAN WiFi WPA WPA2 WPA3 ICMPv6 mDNS "
        "NVR PTZ RTSPS LCD LED OSD HDR POS NFC"
    ).split()
}


def in_words(name: str) -> str:
    """Spell a class name in words: `PortPoeOverview`, "Port PoE overview"."""
    words = re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", " ", name).split()
    spelled = [DOC_WORDS.get(word.lower(), word.lower()) for word in words]
    # `IpV4` and `DnsARecord` are how class names spell IPv4 and an A record.
    text = " ".join(spelled).replace("IP v4", "IPv4").replace("IP v6", "IPv6").replace("DNS a record", "DNS A record")
    spelled = text.split()
    first = spelled[0]
    return " ".join([first if first in DOC_WORDS.values() else first.capitalize(), *spelled[1:]])


def used_names(source: str) -> set[str]:
    """Return the names `source` uses, not counting strings or field names."""
    tokens = [token for token in tokenize.generate_tokens(io.StringIO(source).readline) if token.type != tokenize.NL]
    return {
        token.string
        for token, after in zip(tokens, [*tokens[1:], None], strict=True)
        if token.type == tokenize.NAME and not (after is not None and after.string in {":", "="})
    }


def isort_key(name: str) -> tuple[str, str]:
    """Sort imported names as ruff's isort does: case aside, then by case."""
    return name.lower(), name


def ref_name(schema: Schema) -> str | None:
    """Return the schema a `$ref` names, or `None`."""
    ref = schema.get("$ref")
    return None if ref is None else ref.rsplit("/", 1)[-1]


def members(schema: Schema) -> list[Schema]:
    """Return a `oneOf` or `anyOf` union's members, or none."""
    return cast("list[Schema]", schema.get("oneOf") or schema.get("anyOf") or [])


def is_null(schema: Schema) -> bool:
    """Return whether a schema allows only `null`."""
    return schema.get("type") == "null"


def nullable(schema: Schema) -> bool:
    """Return whether a schema's `type` list allows `null` (OpenAPI 3.1)."""
    kind = schema.get("type")
    return isinstance(kind, list) and "null" in kind


class Writer:
    """Turn an API's spec's schemas into Python source."""

    def __init__(self, spec: Schema, api: Api = NETWORK) -> None:
        self.spec = spec
        self.api = api
        self.schemas: dict[str, Schema] = spec.get("components", {}).get("schemas", {})
        self.tags: dict[str, dict[str, list[str]]] = {}  # variant -> {tag field: [tags]}
        for schema in self.schemas.values():
            discriminator = schema.get("discriminator")
            if discriminator and "mapping" in discriminator:
                for tag, ref in discriminator["mapping"].items():
                    variant = ref.rsplit("/", 1)[-1]
                    tags = self.tags.setdefault(variant, {}).setdefault(discriminator["propertyName"], [])
                    if tag not in tags:
                        tags.append(tag)
        # Inline schemas given a class: name -> (schema, module), and the
        # schema title a name's fields are looked up by.
        self.inline: dict[str, tuple[Schema, str]] = {}
        self.by_content: dict[str, str] = {}  # an inline schema's JSON -> its class
        # Bodies only: a parameter's schema, such as `getDeviceTagPage`'s
        # `filter`, which the spec types as an object by mistake, isn't a model.
        self.areas: dict[str, set[str]] = {}
        self.bodies: list[tuple[str, Schema, str]] = []  # (name, schema, area) of inline bodies
        for path, item in self.spec["paths"].items():
            for method, value in cast("dict[str, Any]", item).items():
                if not isinstance(value, dict) or "responses" not in value:
                    continue  # The path's own `parameters`, not an operation.
                operation = cast("Schema", value)
                area = self.area_of(path, operation)
                for name in self._walk(operation.get("requestBody"), operation.get("responses")):
                    self.areas.setdefault(name, set()).add(area)
                self._find_bodies(method, path, operation, area)
        self.reached = {
            name
            for name in self.areas
            if self.is_model(name) and not self.is_page(name) and name not in self.api.hand_written
        }

    def area_of(self, path: str, operation: Schema) -> str:
        """Return the area of `_resources/` an operation's endpoint is in."""
        tag = operation.get("tags", ["default"])[0]
        if tag in self.api.area_paths:
            parts = self.api.area_paths[tag]
            return next((area for part, area in parts.items() if part and part in path), parts[""])
        if not self.api.areas:
            return field_name(pascal(tag))
        if tag not in self.api.areas:
            raise SystemExit(f"{path} has the tag {tag!r}: add it to the API's areas.")
        return self.api.areas[tag]

    def _find_bodies(self, method: str, path: str, operation: Schema, area: str) -> None:
        """Note an operation's inline bodies that need a class."""
        if not self.api.inline_objects:
            return
        summary = operation.get("operationId") or operation.get("summary") or f"{method} {path}"
        bodies: list[tuple[str, Any]] = [("Request", operation.get("requestBody", {}).get("content", {}))]
        for status, response in operation["responses"].items():
            if str(status).startswith("2"):
                bodies.append(("Response", response.get("content", {})))
        for suffix, content in bodies:
            for media in cast("dict[str, Schema]", content).values():
                schema = cast("Schema", media.get("schema", {}))
                if schema.get("type") == "array":
                    schema = cast("Schema", schema.get("items", {}))
                if "$ref" not in schema and self.needs_class(schema):
                    name = self.name_of(class_name(summary, {}) + suffix)
                    self.bodies.append((name, schema, area))
                    for ref in self._walk(schema):
                        self.areas.setdefault(ref, set()).add(area)

    def name_of(self, default: str) -> str:
        """Return a generated name, or what the API renames it to."""
        return self.api.renames.get(default, default)

    def module(self, title: str) -> str:
        """Return the module a schema's model goes in: its area, or `common`."""
        areas = self.areas[title]
        primary = areas - self.api.secondary_areas
        (area, *others) = sorted(primary or areas)
        return COMMON if others else area

    def _walk(self, *roots: Any) -> set[str]:  # noqa: C901 - a walk over every kind of node
        """Return the schemas `roots` reach, through `$ref`s and mappings."""
        seen: set[str] = set()

        def visit(node: Any) -> None:
            if isinstance(node, dict):
                schema = cast("Schema", node)
                name = ref_name(schema)
                if name is not None:
                    name = self.api.same_as.get(name, name)
                    if name not in seen:
                        seen.add(name)
                        visit(self.schemas[name])
                for key, value in schema.items():
                    if key == "mapping":
                        for ref in cast("dict[str, str]", value).values():
                            visit({"$ref": ref})
                    else:
                        visit(value)
            elif isinstance(node, list):
                for item in cast("list[Any]", node):
                    visit(item)

        for root in roots:
            visit(root)
        return seen

    def is_page(self, name: str) -> bool:
        """Return whether a schema is a list page, which `Page[T]` replaces."""
        properties = self.schemas[name].get("properties", {})
        return bool(self.api.page_fields) and all(key in properties for key in self.api.page_fields)

    def resolve(self, schema: Schema) -> Schema:
        """Return the schema a `$ref` names, or the schema itself."""
        target = ref_name(schema)
        return self.resolve(self.schemas[self.api.same_as.get(target, target)]) if target else schema

    def is_object(self, schema: Schema) -> bool:
        """Return whether a schema is an object with fields, or an `allOf`."""
        return "properties" in schema or "allOf" in schema

    def needs_class(self, schema: Schema) -> bool:
        """Return whether an inline schema gets a class: an object, or union."""
        if self.is_object(schema):
            return True
        return any(self.is_object(self.resolve(member)) or members(member) for member in members(schema))

    def is_model(self, name: str) -> bool:
        """Return whether a named schema gets a class or union, not a type.

        A schema with no type at all, such as Network's empty `Access point
        feature overview`, is a model too: an object the spec doesn't describe.
        """
        schema = self.schemas[name]
        if "discriminator" in schema or self.is_object(schema):
            return True
        if members(schema):
            return self.needs_class(schema)
        return not any(key in schema for key in ("type", "enum", "const"))

    def name(self, title: str) -> str:
        """Return the class name a reference to `title` uses."""
        return class_name(self.api.same_as.get(title, title), self.api.renames)

    def flatten(self, schema: Schema) -> tuple[dict[str, Schema], list[str]]:
        """Return a schema's properties and required names, with its `allOf`."""
        properties: dict[str, Schema] = {}
        required: list[str] = []
        for part in schema.get("allOf", []):
            target = ref_name(part)
            part_properties, part_required = self.flatten(self.schemas[target] if target else part)
            for key, value in part_properties.items():
                # A variant's typed property wins over a base's untyped one.
                if key not in properties or value:
                    properties[key] = value
            required += [name for name in part_required if name not in required]
        properties.update(schema.get("properties", {}))
        for title, extra in self.api.missing_fields.items():
            if schema is self.schemas.get(title):
                properties.update(extra)
        if "required" in schema:
            required = list(schema["required"])
        return properties, required

    def annotation(self, schema: Schema, api_name: str, owner: str = "") -> str:  # noqa: C901, PLR0911, PLR0912
        """Return the Python type of a property's schema.

        `owner` is the class the property is in, which names an inline object.
        """
        target = ref_name(schema)
        if target is not None:
            name = self.api.same_as.get(target, target)
            if self.is_model(name):
                return self.name(target)
            return self.annotation(self.schemas[name], api_name, owner)
        if "allOf" in schema and len(schema["allOf"]) == 1:
            return self.annotation(schema["allOf"][0], api_name, owner)
        if "const" in schema:
            return literal([schema["const"]]).split(" | ")[0]
        if parts := members(schema):
            if self.api.inline_objects and self.needs_class(schema):
                return self.add_inline(f"{owner}{pascal(api_name)}", schema, owner)
            return self.union_annotation(parts, api_name, owner)
        kind: Any = schema.get("type")
        none = " | None" if nullable(schema) else ""
        if isinstance(kind, list):
            kind = next((k for k in cast("list[str]", kind) if k != "null"), None)
        if "enum" in schema:
            return literal(enum_values(schema)) + none
        if kind == "string":
            if api_name in SECRETS:
                return "Secret" + none
            return {"uuid": "UUID", "date-time": "datetime", "date": "date"}.get(schema.get("format", ""), "str") + none
        if kind == "integer":
            return "int" + none
        if kind == "number":
            return "float" + none
        if kind == "boolean":
            return "bool" + none
        if kind == "array":
            return f"list[{self.annotation(schema.get('items', {}), api_name, owner)}]" + none
        if kind == "object" and isinstance(schema.get("additionalProperties"), dict):
            return f"dict[str, {self.annotation(schema['additionalProperties'], api_name, owner)}]" + none
        if self.api.inline_objects and self.is_object(schema):
            return self.add_inline(f"{owner}{pascal(api_name)}", schema, owner) + none
        if kind == "object":
            return "dict[str, Any]" + none
        return "Any"

    def union_annotation(self, parts: list[Schema], api_name: str, owner: str) -> str:
        """Return a union of plain types, with `| None` for `null`.

        A union of `const`s is an open `Literal`, as an enum is.
        """
        values = [self.resolve(part) for part in parts]
        if all("const" in part for part in values if not is_null(part)):
            text = literal([part["const"] for part in values if not is_null(part)])
        else:
            arms: list[str] = []
            for part in parts:
                if not is_null(self.resolve(part)):
                    arm = self.annotation(part, api_name, owner)
                    for piece in arm.split(" | "):
                        if piece not in arms and piece != "None":
                            arms.append(piece)
            text = " | ".join(arms)
        return text + (" | None" if any(is_null(part) for part in values) else "")

    def add_inline(self, name: str, schema: Schema, owner: str) -> str:
        """Give an inline object or union a class, in its owner's module."""
        return self.register(self.name_of(name), schema, self.inline_module(owner))

    def register(self, name: str, schema: Schema, module: str, *, body: bool = False) -> str:
        """Return the class of an inline schema, giving it one if it has none.

        A schema written inline more than once, such as each day of Protect's
        arm schedule, gets one class, named where it's met first: the API's
        renames give it a name that fits every use. An operation's `body`
        reuses such a class, but has its own otherwise, named for the
        operation, even if another operation's body is the same.
        """
        content = json.dumps(schema, sort_keys=True)
        if content in self.by_content:
            known = self.by_content[content]
            if self.inline[known][1] != module:
                self.inline[known] = (schema, COMMON)
            return known
        if not body:
            self.by_content[content] = name
        self.inline[name] = (schema, module)
        return name

    def inline_module(self, owner: str) -> str:
        """Return the module of a class, generated or named."""
        if owner in self.inline:
            return self.inline[owner][1]
        for title in self.reached:
            if self.name(title) == owner:
                return self.module(title)
        for name, _, area in self.bodies:
            if name == owner:
                return area
        raise SystemExit(f"No module for {owner}.")

    def fields(
        self, title: str, properties: dict[str, Schema], required: list[str], tags: dict[str, list[str]], owner: str
    ) -> list[str]:
        """Return a class body's field lines, the tag fields first."""
        lines: list[str] = []
        consts = {key for key, value in properties.items() if "const" in self.resolve(value) and key not in tags}
        for api_name in sorted(properties, key=lambda key: (key not in tags and key not in consts, key)):
            schema = properties[api_name]
            name = field_name(api_name)
            if api_name in tags:
                values = tags[api_name]
                annotation = f"Literal[{', '.join(json.dumps(value) for value in values)}]"
                default = f" = {json.dumps(values[0])}"
            elif api_name in consts:
                value = self.resolve(schema)["const"]
                annotation = literal([value]).split(" | ")[0]
                default = f" = {json.dumps(value)}"
            else:
                annotation = self.annotation(schema, api_name, owner)
                if (title, api_name) in self.api.redacted or (owner, api_name) in self.api.redacted:
                    bare = annotation.removesuffix(" | None")
                    annotation = f"Redacted[{bare}]" + (" | None" if bare != annotation else "")
                default = "" if api_name in required else " = None"
                if default and not annotation.endswith("| None"):
                    annotation += " | None"
            metadata: list[str] = []
            if name != api_name:
                metadata.append(f"alias={json.dumps(api_name)}")
            description = self.api.field_descriptions.get((title, api_name)) or self.description(schema)
            if description:
                metadata.append(f"description={json.dumps(description)}")
            if schema.get("deprecated"):
                metadata.append("deprecated=True")
            if metadata:
                annotation = f"Annotated[{annotation}, Field({', '.join(metadata)})]"
            lines.append(f"    {name}: {annotation}{default}")
        return lines

    def description(self, schema: Schema) -> str:
        """Return a property's description, or its named type's."""
        text = (schema.get("description") or "").strip()
        target = ref_name(schema)
        if not text and target is not None and not self.is_model(self.api.same_as.get(target, target)):
            return self.description(self.schemas[self.api.same_as.get(target, target)])
        if not text and members(schema):
            described = [self.description(part) for part in members(schema) if not is_null(self.resolve(part))]
            return described[0] if len(described) == 1 else ""
        return text

    def describe(self, schema: Schema, name: str) -> str:
        """Return a schema's description for a docstring, or its name."""
        if name in self.api.descriptions:
            return self.api.descriptions[name]
        text = (schema.get("description") or "").strip() or in_words(name)
        return text.replace("\\", "\\\\").replace('"""', "'''")

    def model(
        self, title: str, name: str, properties: dict[str, Schema], required: list[str], schema: Schema | None = None
    ) -> str:
        """Return a class's source."""
        tags = self.tags.get(title, {})
        # A variant whose `allOf` skips the base, such as Teleport client
        # details, still has its union's tag.
        properties = {**dict.fromkeys(tags, {"type": "string"}), **properties}
        if schema is None:
            schema = self.schemas.get(title, {})
        doc = self.describe(schema, name)
        lines = [f"class {name}(ApiModel):", f'    """{doc}"""', ""]
        consts = [key for key, value in properties.items() if "const" in self.resolve(value) and key not in tags]
        if tags or consts:
            fixed = ", ".join(json.dumps(field_name(t)) for t in [*tags, *consts])
            lines += [f"    _tags: ClassVar[tuple[str, ...]] = ({fixed},)", ""]
        lines += self.fields(title, properties, required, tags, name) or ["    pass"]
        return "\n".join(lines)

    def inferred_tag(self, parts: list[Schema]) -> tuple[str, dict[str, Schema]] | None:
        """Return the field whose `const` tells a union's objects apart.

        And each tag's variant, or `None` if no field does.
        """
        variants = [part for part in parts if not is_null(self.resolve(part))]
        if not variants or not all(self.is_object(self.resolve(part)) for part in variants):
            return None
        names = [set(self.flatten(self.resolve(part))[0]) for part in variants]
        shared = names[0].intersection(*names[1:])
        for key in sorted(shared):
            tags = [self.resolve(self.flatten(self.resolve(part))[0][key]).get("const") for part in variants]
            if all(isinstance(tag, str) for tag in tags) and len(set(tags)) == len(tags):
                return key, dict(zip(cast("list[str]", tags), variants, strict=True))
        return None

    def union(self, title: str, name: str, schema: Schema) -> list[str]:
        """Return a union's `type` alias, and `Other...` model if tagged."""
        discriminator = schema.get("discriminator")
        if discriminator and "mapping" in discriminator:
            variants = {tag: {"$ref": ref} for tag, ref in discriminator["mapping"].items()}
            field = cast("str", discriminator["propertyName"])
        elif found := self.inferred_tag(members(schema)):
            field, variants = found
        else:
            return [self.plain_union(name, schema)]
        other = f"Other{name}"
        labels: dict[str, str] = {}
        arms: list[str] = []
        for tag, part in variants.items():
            target = ref_name(part)
            variant = self.name(target) if target else self.add_inline(f"{name}{pascal(tag)}", part, name)
            labels[tag] = variant
            arm = f'Annotated[{variant}, Tag("{variant}")]'
            if arm not in arms:
                arms.append(arm)
        arms.append(f'Annotated[{other}, Tag("{other}")]')
        mapping = ", ".join(f"{json.dumps(tag)}: {json.dumps(label)}" for tag, label in labels.items())
        doc = self.describe(schema, name).rstrip(".")
        alias = (
            f"type {name} = Annotated[\n    {' | '.join(arms)},\n"
            f'    Discriminator(tag_of("{field}", "{field_name(field)}", {{{mapping}}}, "{other}")),\n]\n'
            f'"""{doc}: one of its variants, by `{field_name(field)}`; `{other}` for one siteline doesn\'t know."""'
        )
        properties, required = self.flatten(schema)
        if not properties:
            properties, required = self.common_fields(list(variants.values()))
        properties[field] = {"type": "string"}
        typed = {key: value for key, value in properties.items() if value}
        fallback = self.model(title, other, typed, [key for key in required if key in typed], schema)
        # The tag can't be a known one: the JSON Schema of the union, which
        # AI tools' output is checked against, is a `oneOf`, and without this
        # every known variant would match the fallback too.
        known = json.dumps(sorted(labels))
        fallback = re.sub(
            rf"^    {field_name(field)}: .*$",
            f"    {field_name(field)}: Annotated[\n        str, Field({alias_of(field)}"
            f'json_schema_extra={{"not": {{"enum": {known}}}}})\n    ]',
            fallback,
            count=1,
            flags=re.MULTILINE,
        )
        fallback = fallback.replace(
            f'    """{self.describe(schema, other)}"""',
            f'    """A variant of `{name}` siteline doesn\'t know yet: its common fields."""',
            1,
        )
        fallback = re.sub(r"\n    _tags: ClassVar\[tuple\[str, \.\.\.\]\] = \([^)]*\)\n", "", fallback)
        return [alias, fallback]

    def common_fields(self, variants: list[Schema]) -> tuple[dict[str, Schema], list[str]]:
        """Return the fields every variant has alike, for a union with none."""
        flat = [self.flatten(self.resolve(part)) for part in variants]
        first, _ = flat[0]
        properties = {
            key: value
            for key, value in first.items()
            if all(other.get(key) == value for other, _ in flat[1:]) and "const" not in self.resolve(value)
        }
        required = [key for key in properties if all(key in needed for _, needed in flat)]
        return properties, required

    def plain_union(self, name: str, schema: Schema) -> str:
        """Return a `type` alias of a union no field tells apart."""
        arms: list[str] = []
        for index, part in enumerate(members(schema), 1):
            if is_null(self.resolve(part)):
                arm = "None"
            elif ref_name(part) is None and self.needs_class(part):
                arm = self.add_inline(f"{name}Variant{index}", part, name)
            else:
                arm = self.annotation(part, "", name)
            if arm not in arms:
                arms.append(arm)
        doc = self.describe(schema, name).rstrip(".")
        return f'type {name} = {" | ".join(arms)}\n"""{doc}: the first of these it matches."""'

    def blocks(self, title: str, name: str, schema: Schema) -> list[str]:
        """Return a schema's blocks: a class, or a union and its fallback."""
        if "discriminator" in schema or members(schema):
            return self.union(title, name, schema)
        properties, required = self.flatten(schema)
        return [self.model(title, name, properties, required, schema)]

    def write(self) -> dict[str, str]:
        """Return each module's source, by file name, such as `_devices.py`."""
        blocks: dict[str, str] = {}
        titles: dict[str, str] = {}
        modules: dict[str, str] = {}

        def add(title: str, name: str, schema: Schema, module: str) -> None:
            for block in self.blocks(title, name, schema):
                key = block_name(block)
                if key in blocks:
                    raise SystemExit(f"{title!r} and {titles[key]!r} are both {key}: add a rename.")
                blocks[key], titles[key], modules[key] = block, title, module

        for title in sorted(self.reached - set(self.api.same_as)):
            add(title, self.name(title), self.schemas[title], self.module(title))
        for name, schema, area in self.bodies:
            self.register(name, schema, area, body=True)
        done: set[str] = set()
        while pending := [name for name in self.inline if name not in done]:
            for name in pending:
                done.add(name)
                add(name, name, *self.inline[name])
        for name, (_, module) in self.inline.items():
            modules[name] = module  # A schema met again in another area moves to `_common.py`.
        files = {
            f"_{module}.py": self._module(module, sorted(n for n in blocks if modules[n] == module), blocks, modules)
            for module in sorted(set(modules.values()))
        }
        files["_index.py"] = self._index(modules)
        return files

    def _index(self, modules: dict[str, str]) -> str:
        """Return `_index.py`, which names each model's module."""
        names = sorted(modules, key=isort_key)
        imports = "\n".join(
            f"    from {self.api.package}._{module} import "
            + ", ".join(sorted((name for name in names if modules[name] == module), key=isort_key))
            for module in sorted(set(modules.values()))
        )
        table = "\n".join(f'    "{name}": "_{modules[name]}",' for name in sorted(modules))
        exports = "\n".join(f'    "{name}",' for name in sorted(modules))
        return f'''"""Each generated model's module, for `{self.api.package}` to load.

{MARK}
"""

from typing import TYPE_CHECKING, Final

if TYPE_CHECKING:  # For type checkers: `{self.api.package}` imports each name on first use.
{imports}

__all__ = [
{exports}
]

# Each model's module in `{self.api.package}`.
MODULES: Final[dict[str, str]] = {{
{table}
}}
'''

    def _module(self, module: str, names: list[str], blocks: dict[str, str], modules: dict[str, str]) -> str:
        """Return one area's module: its imports, `__all__` and models."""
        body = "\n\n\n".join(blocks[name] for name in names)
        used = used_names(body)
        imports: list[str] = []
        for source, offered in IMPORTS.items():
            wanted = [name for name in offered if name in used]
            if wanted:
                imports.append(f"from {source} import {', '.join(wanted)}")
        borrowed = sorted((name for name in used if name in modules and modules[name] != module), key=isort_key)
        strays = [name for name in borrowed if modules[name] != COMMON]
        if strays and module not in self.api.secondary_areas:
            raise SystemExit(f"{module} uses {', '.join(strays)} from another area: the walk should share them.")
        for source in sorted({modules[name] for name in borrowed}):
            from_source = [name for name in borrowed if modules[name] == source]
            imports.append(f"from {self.api.package}._{source} import {', '.join(from_source)}")
        stdlib = [line for line in imports if line.split()[1] in {"datetime", "typing", "uuid"}]
        others = [line for line in imports if line not in stdlib]
        third = [line for line in others if not line.split()[1].startswith("siteline")]
        first = [line for line in others if line.split()[1].startswith("siteline")]
        groups = "\n\n".join("\n".join(group) for group in (stdlib, third, first) if group)
        what = "used by more than one area" if module == COMMON else f"of the `{module}` area"
        exports = "\n".join(f'    "{name}",' for name in names)
        # The spec's descriptions are its own: not siteline's docstring style.
        return f'''# ruff: noqa: D205, D209, D415, E501, W505
"""The {self.api.title}'s models {what}, from its OpenAPI spec.

{MARK}
"""

from __future__ import annotations

{groups}

__all__ = [
{exports}
]


{body}
'''


def block_name(block: str) -> str:
    """Return the name a block defines: `type X = ...` or `class X(...)`."""
    found = re.match(r"(?:type|class) (\w+)", block)
    if found is None:
        raise SystemExit(f"Not a block: {block[:40]!r}")
    return found.group(1)


def generated(folder: Path) -> list[Path]:
    """Return the modules in `folder` this script wrote, by their header."""
    return sorted(path for path in folder.glob("_*.py") if MARK in path.read_text())


def write(api: Api, output: Path) -> None:
    """Write an API's models' modules, removing any its spec no longer needs."""
    files = Writer(json.loads(api.spec.read_text()), api).write()
    output.mkdir(parents=True, exist_ok=True)
    for stale in generated(output):
        if stale.name not in files:
            stale.unlink()
    for name, source in files.items():
        (output / name).write_text(source)


def main() -> None:
    """Write the models of every API in `APIS`, or of the one named."""
    parser = argparse.ArgumentParser(description="Write the generated modules of siteline's models from the specs.")
    parser.add_argument("--api", choices=sorted(APIS), help="one API only; every API by default")
    parser.add_argument("--output", type=Path, help="the folder, in place of the package's own (one API only)")
    parser.add_argument("--spec", type=Path, help="a spec with no entry in APIS, to try it (with --package)")
    parser.add_argument("--package", help="the package the modules import each other from, with --spec")
    parser.add_argument("--title", default="API", help="the API's name in the modules' docstrings, with --spec")
    args = parser.parse_args()
    if args.spec:
        if not (args.package and args.output):
            parser.error("--spec needs --package and --output.")
        write(Api(spec=args.spec, package=args.package, title=args.title), args.output)
        return
    if args.output and not args.api:
        parser.error("--output needs --api.")
    for name in [args.api] if args.api else sorted(APIS):
        write(APIS[name], args.output or APIS[name].output)


if __name__ == "__main__":
    main()

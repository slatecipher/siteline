"""Redact raw UniFi responses into samples safe to commit.

    uv run python scripts/redact_samples.py RAW_DIR OUTPUT_DIR

It reads every `*.json` file in RAW_DIR, a folder outside this repository
(raw responses hold WiFi passphrases, MAC and IP addresses and names, and
must never be written inside it), and writes a redacted copy of each to the
output folder. The structure, enum-like values, numbers, booleans and dates
are kept, so the samples still test the models; identifying values are
replaced with stand-ins, each an HMAC of the value under a random key that
the run makes and forgets. Within a run, the same input gives the same
stand-in, so IDs that refer to each other still do; across runs, it doesn't,
so redact samples that refer to each other in one run. Without the key, a
stand-in can't confirm a guess at the value it hides.

- secrets (`passphrase`, `password`, keys) become `REDACTED`;
- UUIDs become other UUIDs, MACs locally administered ones (`02:00:00:...`,
  or `020000...` for one written without colons), other hexadecimal IDs of
  8 or more digits other hexadecimal digits, and IPv4 addresses ones in
  192.0.2.0/24 (TEST-NET-1), with the prefix length;
- a location (`lat`, `long`, `latitude`, `longitude`) becomes 0, and an
  ISP's autonomous system number (`asn`, `ispAsn`) the documentation one,
  64496 (RFC 5398);
- other strings become `<field>-<hash>`, but for an empty string, kept.

Lists are cut to their first three items. Read the output before
committing it: the rules can't know every field.
"""

import argparse
import hashlib
import hmac
import json
import re
import secrets
import sys
import uuid
from pathlib import Path

type Json = dict[str, Json] | list[Json] | str | int | float | bool | None

REPOSITORY = Path(__file__).resolve().parent.parent
SECRETS = frozenset({"passphrase", "password", "secret", "sharedSecret", "presharedKey", "x509", "key"})
# Fields whose values are vocabulary, not data about the network.
KEPT_FIELDS = frozenset({
    "type", "state", "model", "management", "origin", "action", "statusName", "code", "message",
    "firmwareVersion", "applicationVersion", "features", "interfaces", "connector", "standard", "wlanStandard",
    "frequencyGHz", "ipVersion", "protocol", "matchOpposite", "statusCode", "speedMbps", "duplex", "poeStandard",
    "frequencies", "version", "status", "releaseChannel", "deviceState", "controllerStatus", "productLine",
    "firmwareStatus", "metricType", "surface", "access", "reason", "apps", "applications",
})  # fmt: skip
ENUM_LIKE = re.compile(r"^[A-Z0-9_]+$")  # ONLINE, GATEWAY, USER_DEFINED
# A MAC without separators (Site Manager's `mac`), or another hexadecimal ID,
# such as a serial number: ENUM_LIKE would keep them.
BARE_MAC = re.compile(r"^[0-9a-f]{12}$", re.IGNORECASE)
HEX_ID = re.compile(r"^[0-9a-f]{8,}$", re.IGNORECASE)
# Numbers that identify where, or through whom, a console is online.
LOCATION_FIELDS = frozenset({"lat", "long", "latitude", "longitude"})
ASN_FIELDS = frozenset({"asn", "ispAsn"})
DOCUMENTATION_ASN = 64496
UUID_TEXT = re.compile(r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$", re.IGNORECASE)
MAC = re.compile(r"^([0-9a-f]{2}:){5}[0-9a-f]{2}$", re.IGNORECASE)
IPV4 = re.compile(r"^\d+\.\d+\.\d+\.\d+(/\d+)?$")
TIMESTAMP = re.compile(r"^\d{4}-\d\d-\d\dT")
KEPT_ITEMS = 3


def digest(key: bytes, text: str, length: int = 6) -> str:
    """Return the first `length` hex digits of an HMAC-SHA256 of `text`."""
    return hmac.new(key, text.encode(), hashlib.sha256).hexdigest()[:length]


def redact_text(key: bytes, field: str, value: str) -> str:
    """Return a string field's stand-in, or the value if it's vocabulary."""
    if not value:  # "" means none, and identifies nothing
        return value
    if field in SECRETS:
        return "REDACTED"
    if field in ASN_FIELDS:  # a number in one answer, a string in another
        return str(DOCUMENTATION_ASN)
    if UUID_TEXT.match(value):
        return str(uuid.UUID(digest(key, value, 32)))
    if MAC.match(value):
        mac = digest(key, value)
        return "02:00:00:" + ":".join(mac[i : i + 2] for i in (0, 2, 4))
    if BARE_MAC.match(value):
        return ("020000" + digest(key, value)).upper()
    if HEX_ID.match(value):
        return digest(key, value, len(value)).upper()
    if IPV4.match(value):
        prefix = value[value.index("/") :] if "/" in value else ""
        return f"192.0.2.{int(digest(key, value, 2), 16) % 250 + 1}{prefix}"
    if field in KEPT_FIELDS or ENUM_LIKE.match(value) or TIMESTAMP.match(value):
        return value
    return f"{field}-{digest(key, value, 4)}"


def redact(key: bytes, field: str, value: Json) -> Json:
    """Return `value`, the value of `field`, redacted, recursively."""
    if isinstance(value, dict):
        return {name: redact(key, name, item) for name, item in value.items()}
    if isinstance(value, list):
        return [redact(key, field, item) for item in value[:KEPT_ITEMS]]
    if isinstance(value, str):
        return redact_text(key, field, value)
    if isinstance(value, bool):
        return value
    if field in LOCATION_FIELDS and isinstance(value, int | float):
        return 0
    if field in ASN_FIELDS and isinstance(value, int):
        return DOCUMENTATION_ASN
    return value


def main(argv: list[str] | None = None) -> int:
    """Redact every sample in the input folder into the output folder."""
    parser = argparse.ArgumentParser(description="Redact raw UniFi responses into samples.")
    parser.add_argument("raw", type=Path, help="The folder of raw *.json responses, outside this repository.")
    parser.add_argument("output", type=Path, help="The folder to write the redacted samples to.")
    args = parser.parse_args(argv)
    raw: Path = args.raw.resolve()
    if raw.is_relative_to(REPOSITORY):
        parser.error(f"{raw} is inside the repository: keep raw responses outside it.")
    if not raw.is_dir():
        parser.error(f"{raw} isn't a folder.")
    output: Path = args.output
    output.mkdir(parents=True, exist_ok=True)
    files = sorted(raw.glob("*.json"))
    key = secrets.token_bytes(32)  # never written: see the module's docstring
    for file in files:
        sample: Json = json.loads(file.read_text())
        (output / file.name).write_text(json.dumps(redact(key, "", sample), indent=2) + "\n")
    print(f"Redacted {len(files)} files into {output}.", file=sys.stderr)  # noqa: T201
    return 0


if __name__ == "__main__":
    sys.exit(main())

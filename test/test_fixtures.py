"""The committed fixtures: nothing in them looks like a real network's data.

Raw console answers are redacted by `scripts/redact_samples.py` before they're
committed. These checks catch what it, or a hand edit, might let through.
"""

import ipaddress
import json
import re
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pytest

FIXTURES = Path(__file__).resolve().parent / "fixtures"
FILES = sorted(FIXTURES.rglob("*.json"))

DOCUMENTATION_IPV4 = [ipaddress.ip_network(net) for net in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
DOCUMENTATION_IPV6 = ipaddress.ip_network("2001:db8::/32")
MAC = re.compile(r"(?<![0-9a-f:])(?:[0-9a-f]{2}[:-]){5}[0-9a-f]{2}(?![0-9a-f:])", re.IGNORECASE)
BARE_MAC = re.compile(r"^[0-9a-f]{12}$", re.IGNORECASE)
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")
IPV4 = re.compile(r"(?<![\d.])\d{1,3}(?:\.\d{1,3}){3}(?![\d.])")
IPV6 = re.compile(r"(?<![\w:])[0-9a-f]{0,4}(?::[0-9a-f]{0,4}){2,7}(?![\w:])", re.IGNORECASE)
COORDINATES = frozenset({"lat", "long", "latitude", "longitude", "lng"})


def values(field: str, value: Any) -> Iterator[tuple[str, Any]]:
    """Yield every scalar in `value` with the field it's under."""
    if isinstance(value, dict):
        for name, item in value.items():
            yield "", name  # keys too, but not as their own field
            yield from values(name, item)
    elif isinstance(value, list):
        for item in value:
            yield from values(field, item)
    else:
        yield field, value


def problems(text: str) -> list[str]:
    found: list[str] = []
    for field, value in values("", json.loads(text)):
        if field in COORDINATES and value not in (0, "0", "", None):
            found.append(f"coordinates {field}={value!r}")
        if not isinstance(value, str):
            continue
        found += [f"MAC {mac}" for mac in MAC.findall(value) if not mac.startswith("02:")]
        if BARE_MAC.match(value) and not value.startswith("020000"):
            found.append(f"MAC {value}")
        found += [f"email {email}" for email in EMAIL.findall(value)]
        for text_ip in IPV4.findall(value):
            ip = ipaddress.ip_address(text_ip)  # fails on a malformed one, such as 999.1.1.1
            if not any(ip in net for net in DOCUMENTATION_IPV4):
                found.append(f"IPv4 {ip}")
        for text_ip in IPV6.findall(value):
            try:
                ip = ipaddress.ip_address(text_ip)
            except ValueError:  # a time or other colon-separated text
                continue
            if ip not in DOCUMENTATION_IPV6 and ip != ipaddress.IPv6Address("::"):
                found.append(f"IPv6 {ip}")
    return found


def test_there_are_fixtures() -> None:
    assert len(FILES) > 50


@pytest.mark.parametrize("path", FILES, ids=[str(path.relative_to(FIXTURES)) for path in FILES])
def test_a_fixture_holds_nothing_identifying(path: Path) -> None:
    assert problems(path.read_text()) == []


@pytest.mark.parametrize(
    ("sample", "problem"),
    [
        ({"macAddress": "f4:e2:c6:11:22:33"}, "MAC f4:e2:c6:11:22:33"),
        ({"note": "uplink f4-e2-c6-11-22-33"}, "MAC f4-e2-c6-11-22-33"),
        ({"mac": "F4E2C6112233"}, "MAC F4E2C6112233"),
        ({"email": "someone@example.com"}, "email someone@example.com"),
        ({"ipAddress": "192.168.1.20"}, "IPv4 192.168.1.20"),
        ({"subnet": "10.0.0.0/24"}, "IPv4 10.0.0.0"),
        ({"ipv6": "fe80::1"}, "IPv6 fe80::1"),
        ({"location": {"lat": 12.5}}, "coordinates lat=12.5"),
        ({"location": {"longitude": "-34.0"}}, "coordinates longitude='-34.0'"),
    ],
)
def test_the_scan_finds(sample: Any, problem: str) -> None:
    assert problems(json.dumps(sample)) == [problem]


def test_the_scan_passes_stand_ins() -> None:
    sample = {
        "macAddress": "02:00:00:ab:cd:ef",
        "mac": "020000ABCDEF",
        "ipAddress": "192.0.2.1",
        "subnet": "198.51.100.0/24",
        "ipv6": "2001:db8::1",
        "location": {"lat": 0, "long": 0},
        "connectedAt": "2026-11-13T08:03:30Z",
        "id": "2b8b2a3e-1a1a-4c4c-9d9d-0123456789ab",
    }
    assert problems(json.dumps(sample)) == []

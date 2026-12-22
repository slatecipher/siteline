"""The scripts: redacting samples."""

import importlib.util
import json
from pathlib import Path
from types import ModuleType

import pytest

ROOT = Path(__file__).resolve().parent.parent


def load(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


redact = load("redact_samples")

RAW = {
    "offset": 0,
    "data": [
        {
            "id": "2b8b2a3e-1a1a-4c4c-9d9d-0123456789ab",
            "name": "Living room AP",
            "state": "ONLINE",
            "macAddress": "f4:e2:c6:11:22:33",
            "ipAddress": "192.168.1.20",
            "subnet": "192.168.1.0/24",
            "connectedAt": "2026-11-13T08:03:30Z",
            "model": "U7 Pro",
            "securityConfiguration": {"passphrase": "correct horse", "type": "WPA2_PERSONAL"},
            "uplinkDeviceId": "2b8b2a3e-1a1a-4c4c-9d9d-0123456789ab",
            "features": ["accessPoint"],
            "count": 3,
        }
    ]
    * 5,
}


def test_redaction(tmp_path: Path) -> None:
    raw, out = tmp_path / "raw", tmp_path / "out"
    raw.mkdir()
    (raw / "s_devices.json").write_text(json.dumps(RAW))
    assert redact.main([str(raw), str(out)]) == 0
    text = (out / "s_devices.json").read_text()
    for secret in ("correct horse", "Living room", "f4:e2:c6", "192.168.1", "0123456789ab"):
        assert secret not in text
    device = json.loads(text)["data"][0]
    assert len(json.loads(text)["data"]) == 3
    assert device["state"] == "ONLINE"
    assert device["model"] == "U7 Pro"
    assert device["securityConfiguration"] == {"passphrase": "REDACTED", "type": "WPA2_PERSONAL"}
    assert device["macAddress"].startswith("02:00:00:")
    assert device["ipAddress"].startswith("192.0.2.")
    assert device["subnet"].endswith("/24")
    assert device["connectedAt"] == "2026-11-13T08:03:30Z"
    assert device["id"] == device["uplinkDeviceId"]  # the same ID, the same stand-in
    assert device["count"] == 3


# The MAC address (RFC 7042) and ASN (RFC 5398) are documentation ones.
SITE_MANAGER_RAW = {
    "data": [
        {
            "mac": "00005E0053AF",
            "id": "00005E0053AF",
            "serial": "0123456789ABCDEF",
            "shortname": "UDMPROSE",
            "status": "ACTIVE",
            "note": "",
            "location": {"lat": 12.5, "long": -34.0, "radius": 200},
            "ispInfo": {"asn": 64511, "name": "An ISP"},
            "wan": {"ispAsn": 64511, "uptime": 100, "isOnline": True},
        },
        {"wan": {"ispAsn": "64511"}},
    ]
}


def test_redaction_of_bare_macs_hex_ids_locations_and_asns(tmp_path: Path) -> None:
    raw, out = tmp_path / "raw", tmp_path / "out"
    raw.mkdir()
    (raw / "hosts.json").write_text(json.dumps(SITE_MANAGER_RAW))
    assert redact.main([str(raw), str(out)]) == 0
    text = (out / "hosts.json").read_text()
    for secret in ("5E0053", "0123456789", "12.5", "34.0", "64511", "An ISP"):
        assert secret not in text
    host = json.loads(text)["data"][0]
    assert host["mac"].startswith("020000")
    assert len(host["mac"]) == 12
    assert host["mac"] == host["id"]  # the same MAC, the same stand-in
    assert len(host["serial"]) == 16
    assert host["shortname"] == "UDMPROSE"
    assert host["status"] == "ACTIVE"
    assert host["note"] == ""
    assert host["location"] == {"lat": 0, "long": 0, "radius": 200}
    assert host["ispInfo"]["asn"] == host["wan"]["ispAsn"] == 64496
    assert host["wan"]["uptime"] == 100
    assert host["wan"]["isOnline"] is True
    assert json.loads(text)["data"][1]["wan"]["ispAsn"] == "64496"


def test_stand_ins_match_within_a_run_but_not_across_runs(tmp_path: Path) -> None:
    raw = tmp_path / "raw"
    raw.mkdir()
    (raw / "a.json").write_text(json.dumps(RAW))
    (raw / "b.json").write_text(json.dumps(RAW))
    runs = []
    for out in (tmp_path / "first", tmp_path / "second"):
        assert redact.main([str(raw), str(out)]) == 0
        a, b = (json.loads((out / name).read_text())["data"][0] for name in ("a.json", "b.json"))
        assert a == b  # one key per run, so files that refer to each other still do
        runs.append(a)
    first, second = runs
    for field in ("id", "name", "macAddress"):
        assert first[field] != second[field]


def test_raw_samples_inside_the_repository_are_refused(tmp_path: Path) -> None:
    with pytest.raises(SystemExit):
        redact.main([str(ROOT / "test" / "fixtures"), str(tmp_path)])
    with pytest.raises(SystemExit):
        redact.main([str(tmp_path / "missing"), str(tmp_path / "out")])

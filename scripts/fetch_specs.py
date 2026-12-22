"""Download the OpenAPI specs siteline is modeled on into spec/.

They're Ubiquiti's, so the repository holds only `spec/specs.toml`, which
gives each one's file name, URL and SHA-256. Run it with `make specs`:

    uv run python scripts/fetch_specs.py

A spec that's there already, with the right SHA-256, isn't downloaded again,
so later runs work offline. A download with the wrong one isn't saved. One it
replaces, such as `network.json` when its entry moves to a new version, is
kept as `network.previous.json`, to compare the two.
"""

import hashlib
import sys
import tomllib
from pathlib import Path

import httpx2

SPECS = Path(__file__).resolve().parent.parent / "spec"


def fetch(folder: Path) -> list[str]:
    """Download the specs `folder`'s `specs.toml` lists; return the errors."""
    errors: list[str] = []
    listed: dict[str, dict[str, str]] = tomllib.loads((folder / "specs.toml").read_text())
    for name, spec in listed.items():
        path = folder / name
        if path.exists() and _sha256(path.read_bytes()) == spec["sha256"]:
            continue
        try:
            content = httpx2.get(spec["url"], timeout=30, follow_redirects=True).raise_for_status().content
        except httpx2.HTTPError as error:
            errors.append(f"{name}: can't download {spec['url']}: {error}")
            continue
        if (found := _sha256(content)) != spec["sha256"]:
            errors.append(f"{name}: {spec['url']} has the SHA-256 {found}, not specs.toml's. Not saved.")
            continue
        if path.exists():
            path.replace(path.with_suffix(".previous.json"))
        path.write_bytes(content)
        print(f"Downloaded spec/{name}")
    return errors


def _sha256(content: bytes) -> str:
    return hashlib.sha256(content).hexdigest()


if __name__ == "__main__":
    sys.exit("\n".join(fetch(SPECS)) or None)

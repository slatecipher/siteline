"""The docs' samples run, the pages show them as they are, and match the API.

Each sample runs up to the first request it sends, which raises instead of
reaching the network; a sample's `test_` functions run in full.

docs/reference.md shows the package's names with blocks that `make docs`
(scripts/api_reference.py) writes from their docstrings, so their signatures
can't drift from the code.

llms-full.txt is llms.txt and the pages it lists, joined by `make docs`
(scripts/llms_full.py). Every page in docs/ but the guide's index is listed, so
a new page reaches it.
"""

import contextlib
import re
import runpy
import tomllib
from collections.abc import Iterator
from pathlib import Path
from typing import Any, Literal, NoReturn

import httpx2
import pytest
from clientx import Resource
from clientx.tools import list_tools

import siteline
from siteline._config import SavedConsole, save_console

ROOT = Path(__file__).parent.parent
SAMPLES = sorted((ROOT / "docs_src").rglob("*.py"))
SYNC: dict[str, Any] = runpy.run_path(str(ROOT / "scripts" / "sync_docs.py"))
REFERENCE: dict[str, Any] = runpy.run_path(str(ROOT / "scripts" / "api_reference.py"))
LLMS_FULL: dict[str, Any] = runpy.run_path(str(ROOT / "scripts" / "llms_full.py"))
PIN = siteline.key_pin(__import__("ssl").PEM_cert_to_DER_cert((ROOT / "test" / "data" / "console.pem").read_text()))


def test_each_page_shows_its_samples_as_they_are() -> None:
    stale = [page.name for page in SYNC["PAGES"] if SYNC["synced"](page) != page.read_text()]
    assert stale == [], f"Run `make docs` to copy the samples in docs_src/ into {', '.join(stale)}."


def test_the_reference_shows_the_docstrings_as_they_are() -> None:
    page: Path = REFERENCE["PAGE"]
    assert REFERENCE["generated"](page.read_text()) == page.read_text(), (
        "Run `make docs` to write docs/reference.md's generated blocks from the docstrings."
    )


def test_llms_full_holds_the_pages_as_they_are() -> None:
    full: Path = LLMS_FULL["FULL"]
    assert full.read_text() == LLMS_FULL["generated"](), (
        "Run `make docs` to join llms.txt and the pages it lists into llms-full.txt."
    )


def test_llms_txt_lists_every_page() -> None:
    listed = set(LLMS_FULL["pages"]((ROOT / "llms.txt").read_text()))
    assert listed == set((ROOT / "docs").glob("*.md")) - {ROOT / "docs" / "README.md"}


def test_each_python_block_shows_a_sample_and_each_sample_is_shown() -> None:
    unshown: list[str] = []
    for page in SYNC["PAGES"]:
        lines = page.read_text().splitlines()
        unshown += [
            f"{page.name}:{number}"
            for number, line in enumerate(lines, start=1)
            if line == "```python" and (number == 1 or not SYNC["MARKER"].fullmatch(lines[number - 2]))
        ]
    assert unshown == []
    assert SYNC["shown_samples"]() == set(SAMPLES)


class RequestSentError(Exception):
    """Stop a sample at the first request it sends."""


@pytest.mark.parametrize("sample", SAMPLES, ids=lambda path: str(path.relative_to(ROOT / "docs_src")))
def test_the_sample_runs(sample: Path, monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    def stop(*_: object) -> NoReturn:
        raise RequestSentError

    async def astop(*_: object) -> NoReturn:
        raise RequestSentError

    monkeypatch.setattr(httpx2.HTTPTransport, "handle_request", stop)
    monkeypatch.setattr(httpx2.AsyncHTTPTransport, "handle_async_request", astop)
    for variable in ("UNIFI_API_KEY", "UNIFI_SITE_MANAGER_KEY", "UNIFI_WEBHOOK_SECRET"):
        monkeypatch.setenv(variable, "docs-sample")
    monkeypatch.setenv("UNIFI_HOST", "192.168.1.1")
    monkeypatch.setenv("UNIFI_KEY_PIN", PIN)
    monkeypatch.setenv("SITELINE_CONFIG_DIR", str(tmp_path / "saved"))
    save_console(
        "home", SavedConsole(api_key="docs-sample", host="192.168.1.1", key_pin=PIN), directory=tmp_path / "saved"
    )
    monkeypatch.chdir(tmp_path)
    (tmp_path / "unifi-console.pem").write_text((ROOT / "test" / "data" / "console.pem").read_text())
    with contextlib.suppress(RequestSentError):
        namespace = runpy.run_path(str(sample), run_name="docs_sample")
        for name, value in namespace.items():
            if name.startswith("test_") and callable(value):
                value()


@pytest.mark.parametrize(("app", "name"), [("network", "UniFi Network"), ("protect", "UniFi Protect")])
def test_compatibility_names_each_apps_version(app: Literal["network", "protect"], name: str) -> None:
    assert f"**{name} {siteline.NETWORK_VERSIONS[app]}**" in (ROOT / "docs" / "compatibility.md").read_text()


@pytest.mark.parametrize("app", ["network", "protect"])
def test_network_versions_match_the_specs_urls(app: Literal["network", "protect"]) -> None:
    # Protect's spec calls itself 0.0.0, so only its URL has the release.
    specs = tomllib.loads((ROOT / "spec" / "specs.toml").read_text())
    assert f"/{app}/v{siteline.NETWORK_VERSIONS[app]}/" in specs[f"{app}.json"]["url"]


def _methods(resource: object, path: str) -> Iterator[str]:
    for name, member in vars(type(resource)).items():
        if name.startswith("_"):
            continue
        value = getattr(resource, name)
        if isinstance(value, Resource):
            yield from _methods(value, f"{path}.{name}")
        elif callable(member):
            yield f"{path}.{name}"


@pytest.mark.parametrize(
    ("client", "prefix", "deepest"),
    [
        (siteline.UniFiNetwork, "api", "api.dpi.categories.list"),
        (siteline.UniFiProtect, "protect", "protect.arm_profiles.external.disarm"),
    ],
)
def test_the_reference_shows_every_method(client: Any, prefix: str, deepest: str) -> None:
    api = client.local("192.0.2.1", auth=siteline.ApiKey("docs"))
    methods: list[str] = []
    for name in vars(client):
        # Each is mounted lazily: only an instance's attribute is a Resource.
        resource = None if name.startswith("_") else getattr(api, name)
        if isinstance(resource, Resource):
            methods += _methods(resource, f"{prefix}.{name}")
    assert deepest in methods
    page = (ROOT / "docs/reference.md").read_text()
    assert [method for method in methods if f"`{method}(" not in page] == []


@pytest.mark.parametrize(
    ("api", "app"),
    [
        (siteline.UniFiNetwork.local("192.0.2.1", auth=siteline.ApiKey("docs")), "network"),
        (siteline.UniFiProtect.local("192.0.2.1", auth=siteline.ApiKey("docs")), "protect"),
        (siteline.UniFiSiteManager(auth=siteline.ApiKey("docs")), "site_manager"),
    ],
    ids=["network", "protect", "site_manager"],
)
def test_the_mcp_page_lists_every_area(api: Any, app: str) -> None:
    page = (ROOT / "docs/mcp.md").read_text()
    tables = [table.split("\n\n", 1)[0] for table in page.split("| Area | Tools |")[1:]]
    listed = re.findall(rf"^\| `{app}\.(\w+)` \|", "\n".join(tables), flags=re.MULTILINE)
    assert listed == sorted({tool.tags[0] if tool.tags else tool.name for tool in list_tools(api)})


def test_the_disclaimer() -> None:
    readme = (ROOT / "README.md").read_text()
    assert "not made, endorsed or supported by Ubiquiti" in readme
    assert "third-party" in readme

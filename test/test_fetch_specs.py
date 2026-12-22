"""`make specs`, and that the repository lists every spec it reads."""

import hashlib
import importlib.util
import subprocess
import tomllib
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx2
import pytest

ROOT = Path(__file__).resolve().parent.parent
BODY = b'{"openapi": "3.1.0"}'
type Serve = Callable[..., httpx2.MockTransport]


@pytest.fixture
def fetch(monkeypatch: pytest.MonkeyPatch) -> Any:
    """Run `fetch(folder, transport)` with the transport for a network."""
    loader = importlib.util.spec_from_file_location("fetch_specs", ROOT / "scripts" / "fetch_specs.py")
    assert loader is not None
    assert loader.loader is not None
    module = importlib.util.module_from_spec(loader)
    loader.loader.exec_module(module)

    def run(folder: Path, transport: httpx2.MockTransport) -> list[str]:
        monkeypatch.setattr(httpx2, "get", httpx2.Client(transport=transport).get)
        return module.fetch(folder)

    return run


@pytest.fixture
def folder(tmp_path: Path) -> Path:
    sha256 = hashlib.sha256(BODY).hexdigest()
    (tmp_path / "specs.toml").write_text(f'["a.json"]\nurl = "https://specs.test/a"\nsha256 = "{sha256}"\n')
    return tmp_path


def test_a_missing_spec_is_downloaded_once(fetch: Any, folder: Path, serve: Serve, sent: list[httpx2.Request]) -> None:
    transport = serve(httpx2.Response(200, content=BODY))
    assert fetch(folder, transport) == []
    assert (folder / "a.json").read_bytes() == BODY
    assert fetch(folder, transport) == []
    assert [str(request.url) for request in sent] == ["https://specs.test/a"]


def test_a_replaced_copy_is_kept_to_compare(fetch: Any, folder: Path, serve: Serve) -> None:
    (folder / "a.json").write_text("the last version")
    assert fetch(folder, serve(httpx2.Response(200, content=BODY))) == []
    assert (folder / "a.json").read_bytes() == BODY
    assert (folder / "a.previous.json").read_text() == "the last version"


@pytest.mark.parametrize(
    ("status", "body", "message"),
    [(200, b"other", hashlib.sha256(b"other").hexdigest()), (404, b"", "can't download https://specs.test/a")],
)
def test_a_bad_download_is_not_saved(
    fetch: Any, folder: Path, serve: Serve, status: int, body: bytes, message: str
) -> None:
    (folder / "a.json").write_text("the last version")
    (error,) = fetch(folder, serve(httpx2.Response(status, content=body)))
    assert message in error
    assert [path.name for path in folder.glob("*.json")] == ["a.json"]
    assert (folder / "a.json").read_text() == "the last version"


def test_every_spec_conformance_reads_is_listed() -> None:
    listed = tomllib.loads((ROOT / "spec" / "specs.toml").read_text())
    clients = tomllib.loads((ROOT / "conformance.toml").read_text())["client"]
    assert {Path(client["spec"]).name for client in clients} <= set(listed)


def test_git_ignores_the_specs() -> None:
    listed = [f"spec/{name}" for name in tomllib.loads((ROOT / "spec" / "specs.toml").read_text())]
    ignored = subprocess.run(["git", "check-ignore", "--no-index", *listed], cwd=ROOT, capture_output=True, text=True)
    assert ignored.stdout.split() == listed

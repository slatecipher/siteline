"""`make specs-check`: what it reports, and its exit codes."""

import hashlib
import importlib.util
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any

import httpx2
import pytest

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://developer.ui.com"
BODY = b"{}"
LISTED = {"network.json": {"url": f"{SITE}/network/v1.0.0/openapi.json", "sha256": hashlib.sha256(BODY).hexdigest()}}
type Check = Callable[..., Any]


def services(**versions: str) -> httpx2.Response:
    return httpx2.Response(200, json=[{"id": api, "latestVersion": f"v{v}"} for api, v in versions.items()])


def llms(**versions: str) -> httpx2.Response:
    return httpx2.Response(200, text="\n".join(f"- [x]({SITE}/{a}/v{v}/openapi.json): y" for a, v in versions.items()))


@pytest.fixture
def check(monkeypatch: pytest.MonkeyPatch) -> Check:
    """Run the check with answers by path, over the up-to-date ones."""
    loader = importlib.util.spec_from_file_location("check_specs", ROOT / "scripts" / "check_specs.py")
    assert loader is not None
    assert loader.loader is not None
    module = importlib.util.module_from_spec(loader)
    sys.modules["check_specs"] = module  # its dataclass looks its module up
    loader.loader.exec_module(module)

    def run(answers: dict[str, httpx2.Response] | None = None) -> Any:
        by_path = {
            "/api/services": services(network="1.0.0"),
            "/llms.txt": llms(network="1.0.0"),
            "/network/v1.0.0/openapi.json": httpx2.Response(200, content=BODY),
            "/network/v1.1.0/openapi.json": httpx2.Response(200, content=BODY),
        } | (answers or {})
        site = httpx2.Client(transport=httpx2.MockTransport(lambda request: by_path[request.url.path]))
        monkeypatch.setattr(httpx2, "get", site.get)
        return module.check(LISTED)

    return run


def test_up_to_date(check: Check) -> None:
    report = check()
    assert report.exit_code == 0
    assert str(report) == "Every spec is up to date."


def test_a_new_version_and_a_new_api_are_reported_once(check: Check) -> None:
    report = check({
        "/api/services": services(network="1.1.0", access="2.0.0"),
        "/llms.txt": llms(network="1.1.0", access="2.0.0"),
    })  # fmt: skip
    assert report.exit_code == 1
    assert report.findings == [
        f"**access 2.0.0** is out (an API we don't list): {SITE}/access/v2.0.0/openapi.json",
        f"**network 1.1.0** is out (we have 1.0.0): {SITE}/network/v1.1.0/openapi.json"
        " - the same file as ours, so only the version changes.",
    ]
    assert "Updating a spec" in str(report)


def test_a_new_version_whose_spec_changed(check: Check) -> None:
    report = check({
        "/api/services": services(network="1.1.0"),
        "/network/v1.1.0/openapi.json": httpx2.Response(200, content=b"new"),
    })  # fmt: skip
    (finding,) = report.findings
    assert finding.endswith(f" - its spec changed, and its SHA-256 is `{hashlib.sha256(b'new').hexdigest()}`.")


def test_a_new_version_is_reported_when_its_spec_cannot_be_downloaded(check: Check) -> None:
    report = check({
        "/api/services": services(network="1.1.0"),
        "/network/v1.1.0/openapi.json": httpx2.Response(500),
    })  # fmt: skip
    assert report.exit_code == 1
    assert report.findings == [f"**network 1.1.0** is out (we have 1.0.0): {SITE}/network/v1.1.0/openapi.json"]
    assert "Can't download" in str(report)


@pytest.mark.parametrize(
    "answers",
    [{"/api/services": services(network="1.1.0")}, {"/llms.txt": llms(network="1.1.0")}],
    ids=["json", "llms"],
)
def test_either_source_is_enough(check: Check, answers: dict[str, httpx2.Response]) -> None:
    assert [finding.split(" is out")[0] for finding in check(answers).findings] == ["**network 1.1.0**"]


@pytest.mark.parametrize(
    ("answer", "message"),
    [
        (httpx2.Response(200, content=b"edited"), "changed without a new version"),
        (httpx2.Response(404), "is gone"),
    ],
)
def test_a_listed_spec_that_changed_or_went(check: Check, answer: httpx2.Response, message: str) -> None:
    report = check({"/network/v1.0.0/openapi.json": answer})
    assert report.exit_code == 1
    assert message in str(report)


@pytest.mark.parametrize(
    ("path", "answer", "message"),
    [
        ("/api/services", httpx2.Response(404), "Can't read"),
        ("/api/services", httpx2.Response(200, text="<html>"), "Can't read"),
        ("/api/services", httpx2.Response(200, json={"services": []}), "Can't read"),
        ("/api/services", services(), "names no specs"),
        ("/api/services", services(network="1.0.0", protect="1.0.0"), None),
        ("/llms.txt", httpx2.Response(200, text="moved"), "names no specs"),
        ("/network/v1.0.0/openapi.json", httpx2.Response(500), "Can't download"),
    ],
    ids=["gone", "html", "shape", "empty", "finding", "llms", "server-error"],
)
def test_what_cannot_be_checked_is_not_up_to_date(
    check: Check, path: str, answer: httpx2.Response, message: str | None
) -> None:
    report = check({path: answer})
    if message is None:
        assert (report.exit_code, report.problems) == (1, [])
    else:
        assert (report.exit_code, report.findings) == (2, [])
        assert message in str(report)

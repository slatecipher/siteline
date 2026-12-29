"""Check whether Ubiquiti has published specs `spec/specs.toml` doesn't list.

It has no feed of new specs, so this compares the list with the two places
that name the current ones, and downloads each listed spec to compare its
SHA-256:

- `developer.ui.com/api/services`: JSON, but undocumented.
- `developer.ui.com/llms.txt`: documented, and cached for an hour.

It downloads a new version's spec too, to say whether it's the same file.

Run it with `make specs-check`. It prints a report in Markdown, which
`.github/workflows/specs.yml` puts in an issue each week there's something to
do. The exit code is 0 when the list is up to date, 1 when it isn't, and 2
when it's up to date as far as this could check, but something didn't answer
as expected.
"""

import hashlib
import re
import sys
import tomllib
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import httpx2

SITE = "https://developer.ui.com"
SPECS = Path(__file__).resolve().parent.parent / "spec" / "specs.toml"
_SPEC_URL = re.compile(rf"{re.escape(SITE)}/([\w-]+)/v([\w.-]+)/openapi\.json")


@dataclass
class Report:
    """What to do about the specs, and what couldn't be checked."""

    findings: list[str] = field(default_factory=list[str])
    problems: list[str] = field(default_factory=list[str])

    @property
    def exit_code(self) -> int:
        """1 for findings, 2 for problems alone, 0 for neither."""
        return 1 if self.findings else 2 if self.problems else 0

    def __str__(self) -> str:
        if not self.findings and not self.problems:
            return "Every spec is up to date."
        parts: list[str] = []
        if self.findings:
            parts += ["Ubiquiti's specs differ from `spec/specs.toml`:", _bullets(self.findings)]
            parts.append('"Updating a spec" in CONTRIBUTING.md has the steps.')
        if self.problems:
            parts += ["Not everything could be checked:", _bullets(self.problems)]
        return "\n\n".join(parts)


def check(listed: dict[str, dict[str, str]]) -> Report:
    """Compare the listed specs with those Ubiquiti publishes now."""
    report = Report()
    ours = _versions("\n".join(spec["url"] for spec in listed.values()))
    sha256s = {api: spec["sha256"] for spec in listed.values() for api in _versions(spec["url"])}
    published: dict[str, set[str]] = {}
    for url, read in ((f"{SITE}/api/services", _services), (f"{SITE}/llms.txt", _llms)):
        try:
            current = read(httpx2.get(url, timeout=30, follow_redirects=True).raise_for_status())
        except (httpx2.HTTPError, ValueError, KeyError, TypeError) as error:
            report.problems.append(f"Can't read {url}: {type(error).__name__}: {error}")
            continue
        if not current:
            report.problems.append(f"{url} names no specs: its format may have changed.")
            continue
        report.problems += [f"{url} no longer names {api}'s spec." for api in sorted(set(ours) - set(current))]
        for api, version in current.items():
            published.setdefault(api, set()).add(version)
    for api, versions in sorted(published.items()):
        for version in sorted(versions - {ours.get(api, "")}):
            had = f"we have {ours[api]}" if api in ours else "an API we don't list"
            url = f"{SITE}/{api}/v{version}/openapi.json"
            note = _difference(url, sha256s[api], report) if api in ours else ""
            report.findings.append(f"**{api} {version}** is out ({had}): {url}{note}")
    for name, spec in listed.items():
        _compare(name, spec, report)
    return report


def _difference(url: str, sha256: str, report: Report) -> str:
    """Say whether a new version's spec is the file we have, by its SHA-256.

    Ubiquiti publishes a spec with each release of an application, even one
    that doesn't change its API.
    """
    try:
        found = _sha256(url)
    except httpx2.HTTPError as error:
        report.problems.append(f"Can't download {url}: {type(error).__name__}: {error}")
        return ""
    if found == sha256:
        return " - the same file as ours, so only the version changes."
    return f" - its spec changed, and its SHA-256 is `{found}`."


def _compare(name: str, spec: dict[str, str], report: Report) -> None:
    """Report a listed spec that's gone, or changed without a new version."""
    try:
        found = _sha256(spec["url"])
    except httpx2.HTTPError as error:
        if isinstance(error, httpx2.HTTPStatusError) and error.response.status_code in (404, 410):
            report.findings.append(f"**{name}** is gone, so a fresh checkout can't run the tests: {spec['url']}")
            return
        report.problems.append(f"Can't download {spec['url']}: {type(error).__name__}: {error}")
        return
    if found != spec["sha256"]:
        report.findings.append(f"**{name}** changed without a new version. Its SHA-256 is now `{found}`: {spec['url']}")


def _sha256(url: str) -> str:
    response = httpx2.get(url, timeout=30, follow_redirects=True)
    return hashlib.sha256(response.raise_for_status().content).hexdigest()


def _services(response: httpx2.Response) -> dict[str, str]:
    services: list[dict[str, Any]] = response.json()
    return {service["id"]: service["latestVersion"].removeprefix("v") for service in services}


def _llms(response: httpx2.Response) -> dict[str, str]:
    return _versions(response.text)


def _versions(text: str) -> dict[str, str]:
    """Return each API's version, from the spec URLs in `text`."""
    return {match[1]: match[2] for match in _SPEC_URL.finditer(text)}


def _bullets(lines: list[str]) -> str:
    return "\n".join(f"- {line}" for line in lines)


if __name__ == "__main__":
    result = check(tomllib.loads(SPECS.read_text()))
    print(result)
    sys.exit(result.exit_code)

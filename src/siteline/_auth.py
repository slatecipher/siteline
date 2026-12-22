"""`ApiKey`, which sends a UniFi API key."""

import re
from collections.abc import Generator

import httpx2

_KEY = re.compile(r"[!-~]+")  # visible ASCII: no spaces, line breaks or non-ASCII


class ApiKey(httpx2.Auth):
    """Send a UniFi API key in the `X-API-KEY` header of every request.

    A local console takes a key from its UniFi Network application
    (Integrations, then Create API Key); the cloud connector takes a Site
    Manager key (unifi.ui.com, Settings, API Keys). The key acts with its
    creator's rights, so keep it out of code: read it from the environment or
    a secrets store. Its `repr` never shows it.
    """

    def __init__(self, key: str) -> None:
        """Wrap `key`, less any whitespace around it.

        httpx2 refuses a header value with a space, tab or line break before
        sending it, so a key can't inject a header; but its error repeats the
        value, and a non-ASCII key fails only when sent. This checks at once,
        with a message that never repeats the key. The format isn't
        documented, so any visible ASCII character is allowed.

        Raises:
            ValueError: If `key` is empty or only whitespace, or has any other
                character than visible ASCII, such as a space, tab, line
                break or letter outside ASCII.
        """
        key = key.strip()
        if not key:
            raise ValueError("The API key is empty.")
        if not _KEY.fullmatch(key):
            raise ValueError("The API key has a character an API key can't have, such as a space or line break.")
        self._key = key

    def auth_flow(self, request: httpx2.Request) -> Generator[httpx2.Request, httpx2.Response]:  # noqa: D102
        request.headers["X-API-KEY"] = self._key
        yield request

    def __repr__(self) -> str:
        return "ApiKey('********')"

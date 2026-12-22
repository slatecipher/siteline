"""What every app on a console shares: the constructors and their checks.

A console serves its apps, such as UniFi Network, each under its own path,
at the same address, with the same key pin, on the network or through
Ubiquiti's cloud connector. `ConsoleApp` builds a client for any of them.
"""

import ssl
import warnings
from pathlib import Path
from typing import Any, ClassVar, Self, cast
from urllib.parse import quote

from clientx import Retry
from httpx2 import URL, AsyncBaseTransport, Auth, BaseTransport

from siteline._auth import ApiKey
from siteline._config import ConsoleConfig, LocalConsole, load_config
from siteline._constants import APP_PATH, CLOUD_TIMEOUT, CONNECTOR_RETRY, CONNECTOR_URL, INSECURE, LOCAL_TIMEOUT


class ConsoleApp[TransportT: BaseTransport | AsyncBaseTransport]:
    """The constructors every app's clients share, such as `UniFiNetwork`'s.

    A subclass names its app, as `_app = "network"`: the app's API is at
    `/proxy/{app}/integration/v1` on the console, and through the connector.
    """

    _app: ClassVar[str]

    def __init__(
        self,
        base_url: URL | str,
        *,
        auth: Auth,
        verify: ssl.SSLContext | str | bool = True,
        timeout: float = LOCAL_TIMEOUT,
        retry: Retry | None = None,
        transport: TransportT | None = None,
    ) -> None:
        """Create a client for the app's API at `base_url`.

        Prefer `local()` for a console on your network, and `cloud()` to go
        through Ubiquiti's cloud connector: they build the URL. A client's
        attributes group the endpoints by area, such as `api.devices`. A 4xx
        or 5xx response raises `clientx.StatusError`, an
        `httpx2.HTTPStatusError`, whose `body` is the error's model.

        Args:
            base_url: The API's URL, up to and including `/v1`, such as
                `https://192.168.1.1/proxy/network/integration/v1`.
            auth: The credentials: `ApiKey(key)` for an API key, or an
                `httpx2.Auth` of your own.
            verify: How to check the console's certificate: `True` for a CA's
                (the default), an `ssl.SSLContext` from `console_key()` or
                `console_certificate()` for the console's own, a CA file's
                path, or `False` to skip the check, which warns.
            timeout: Seconds to wait for the console.
            retry: When to send a request again, such as after a 429.
            transport: Sends the requests in place of the network, such as an
                `httpx2.MockTransport` in tests.
        """
        if verify is False:
            warnings.warn(INSECURE, UserWarning, stacklevel=2)
        options: dict[str, Any] = {"auth": auth, "verify": verify, "timeout": timeout, "retry": retry}
        # `super()` is `ClientX` or `AsyncClientX`, next in the subclass's MRO.
        cast("Any", super()).__init__(base_url, transport=transport, **options)

    @classmethod
    def local(
        cls,
        host: str,
        *,
        auth: Auth,
        port: int | None = None,
        verify: ssl.SSLContext | str | bool = True,
        timeout: float = LOCAL_TIMEOUT,
        retry: Retry | None = None,
        transport: TransportT | None = None,
    ) -> Self:
        """Create a client for a console on your network, by its address.

        The URL is `https://{host}/proxy/{app}/integration/v1`, such as
        `/proxy/network/integration/v1` for UniFi Network. A console's
        certificate is self-signed, so pass `verify=console_key(pin)` with
        the pin `siteline trust HOST` prints; the default check refuses it.

        Args:
            host: The console's address or name, such as `192.168.1.1`, with
                no scheme or path.
            auth: `ApiKey(key)`, with a key from the console's UniFi
                Network application (Integrations, then Create API Key), or
                an `httpx2.Auth` of your own.
            port: The HTTPS port, if not 443.
            verify: How to check the console's certificate; see `__init__`.
            timeout: Seconds to wait for the console.
            retry: When to send a request again; none by default.
            transport: Sends the requests in place of the network.

        Raises:
            ValueError: If `host` has a scheme, path or port of its own.
        """
        if not host or any(char in host for char in "/?#@") or host.count(":") == 1:
            raise ValueError(f"Give the console's address alone, such as 192.168.1.1, not {host!r}.")
        url = URL(scheme="https", host=host.strip("[]"), port=port, path=APP_PATH.format(app=cls._app))
        return cls(
            url,
            auth=auth,
            verify=verify,
            timeout=timeout,
            retry=retry,
            transport=transport,
        )

    @classmethod
    def cloud(
        cls,
        console_id: str,
        *,
        auth: Auth,
        timeout: float = CLOUD_TIMEOUT,
        retry: Retry | None = CONNECTOR_RETRY,
        transport: TransportT | None = None,
    ) -> Self:
        """Create a client for a console, through Ubiquiti's cloud connector.

        The URL is `https://api.ui.com/v1/connector/consoles/{console_id}`
        followed by the console's own path. The connector allows 100
        requests a minute per console, answers 429 past that, and waits 25
        seconds for the console; by default, a 429 is sent again after the
        wait it asks for. The console needs UniFi OS 5.0.3 or later.

        Args:
            console_id: The console's ID in Site Manager, such as
                `942A6FF6...:1234567890`, from Site Manager's hosts list.
            auth: `ApiKey(key)`, with a Site Manager key (unifi.ui.com,
                Settings, API Keys) that can reach the console, or an
                `httpx2.Auth` of your own.
            timeout: Seconds to wait for the connector.
            retry: When to send a request again; `None` for never.
            transport: Sends the requests in place of the network.

        Raises:
            ValueError: If `console_id` is empty or has a `/`.
        """
        if not console_id or "/" in console_id:
            raise ValueError(f"Not a console ID: {console_id!r}.")
        url = CONNECTOR_URL.format(console_id=quote(console_id, safe=":")) + APP_PATH.format(app=cls._app)
        return cls(url, auth=auth, timeout=timeout, retry=retry, transport=transport)

    @classmethod
    def from_config(
        cls,
        console: str | ConsoleConfig | None = None,
        *,
        directory: Path | None = None,
        transport: TransportT | None = None,
    ) -> Self:
        """Create a client for a console `siteline setup` saved.

        It uses the saved console's API key, and `local()` with its key pin or
        certificate for a console on your network, or `cloud()`, with its
        retries, for one through the cloud connector.

        Args:
            console: The saved console's name, such as `home`, a console
                `siteline.config.load_config()` loaded, or `None` for the
                default one.
            directory: The folder of the saved files, in place of the
                default; see `load_config()`.
            transport: Sends the requests in place of the network.

        Raises:
            KeyError: If no console of that name is saved.
            FileNotFoundError: If nothing is saved, or a file is missing.
            ValueError: If a saved file has a wrong value.
        """
        if console is None or isinstance(console, str):
            configs = load_config(directory=directory)
            if console is not None and console not in configs:
                raise KeyError(f"No console named {console} is saved. The saved ones are {', '.join(configs)}.")
            console = configs.default if console is None else configs[console]
        auth = ApiKey(console.api_key)
        if isinstance(console, LocalConsole):
            return cls.local(console.host, port=console.port, auth=auth, verify=console.verify, transport=transport)
        return cls.cloud(console.console_id, auth=auth, transport=transport)

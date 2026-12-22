"""The Pydantic models of the UniFi Network API's bodies.

Most are generated from the API's spec (`scripts/gen_models.py`), a module
per area, as `_devices.py`, and `_common.py` for those areas share; the page,
error and base models are written by hand. Each generated model is imported
the first time it's used, so `import siteline` doesn't load them all.

A field a model doesn't declare, such as one a newer UniFi Network adds, is
dropped, so only declared fields, with secrets masked, reach AI tools. A
union of variants, such as `ClientDetails`, is decoded into the variant its
tag names, or its `Other...` model, with the fields every variant has, for a
tag siteline doesn't know.

Example:
    import os

    from siteline import ApiKey, UniFiNetwork, console_key
    from siteline.network.models import WiredClientDetails

    key, pin = os.environ["UNIFI_API_KEY"], os.environ["UNIFI_KEY_PIN"]
    api = UniFiNetwork.local("192.168.1.1", auth=ApiKey(key),
                             verify=console_key(pin))
    with api:
        site = api.sites.default()
        for client in api.clients.iter(site.id):
            details = api.clients.get(site.id, client.id)
            if isinstance(details, WiredClientDetails):
                print(details.name, details.uplink_device_id)
"""

import importlib
from typing import TYPE_CHECKING, Any

from siteline._model_base import REVEAL_SECRETS, ApiModel, Secret
from siteline.network.models import _index
from siteline.network.models._errors import (
    ApiError,
    ApiErrorCode,
    ConnectorError,
    ConsoleError,
    ConsoleErrorDetail,
    ErrorBody,
)
from siteline.network.models._page import Page

if TYPE_CHECKING:
    from siteline.network.models._index import *  # noqa: F403 - the generated models, which `__getattr__` loads

__all__ = [  # noqa: PLE0604 - pyright reads `_index.__all__`
    "REVEAL_SECRETS",
    "ApiError",
    "ApiErrorCode",
    "ApiModel",
    "ConnectorError",
    "ConsoleError",
    "ConsoleErrorDetail",
    "ErrorBody",
    "Page",
    "Secret",
]
__all__ += _index.__all__


def __getattr__(name: str) -> Any:
    """Import a generated model from its module the first time it's used."""
    module = _index.MODULES.get(name)
    if module is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(importlib.import_module(f"{__name__}.{module}"), name)
    globals()[name] = value  # Later uses find it without this function.
    return value


def __dir__() -> list[str]:
    return sorted({*globals(), *__all__})

"""The Pydantic models of the UniFi Protect API's bodies.

Most are generated from the API's spec (`scripts/gen_models.py`), a module
per area, as `_cameras.py`, and `_common.py` for those areas share; the error
models are written by hand. Each generated model is imported the first time
it's used, so `import siteline` doesn't load them all.

A field a model doesn't declare is dropped, so only declared fields reach AI
tools, and personal data and stream URLs are `Redacted`. A union of
variants, such as `Device`, is decoded into the variant its tag names, or its
`Other...` model, with the fields every variant has, for a tag siteline
doesn't know.

Example:
    from siteline.protect.models import Camera, Device, OtherDevice
"""

import importlib
from typing import TYPE_CHECKING, Any

from siteline._model_base import ApiModel, Redacted
from siteline.protect.models import _index
from siteline.protect.models._errors import ConnectorError, ConsoleError, ConsoleErrorDetail, ErrorBody, ProtectError

if TYPE_CHECKING:
    from siteline.protect.models._index import *  # noqa: F403 - the generated models, which `__getattr__` loads
    from siteline.protect.models._messages import UpdateMessage

__all__ = [  # noqa: PLE0604 - pyright reads `_index.__all__`
    "ApiModel",
    "ConnectorError",
    "ConsoleError",
    "ConsoleErrorDetail",
    "ErrorBody",
    "ProtectError",
    "Redacted",
]
__all__ += _index.__all__
__all__ += ["UpdateMessage"]

# Hand-written names that import generated models, loaded as they are.
_HAND_WRITTEN = {"UpdateMessage": "_messages"}


def __getattr__(name: str) -> Any:
    """Import a generated model from its module the first time it's used."""
    module = _index.MODULES.get(name) or _HAND_WRITTEN.get(name)
    if module is None:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    value = getattr(importlib.import_module(f"{__name__}.{module}"), name)
    globals()[name] = value  # Later uses find it without this function.
    return value


def __dir__() -> list[str]:
    return sorted({*globals(), *__all__})

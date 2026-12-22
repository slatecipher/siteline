from collections.abc import Mapping
from importlib.metadata import version
from types import MappingProxyType
from typing import Final, Literal

__version__ = version("siteline")

NETWORK_VERSIONS: Final[Mapping[Literal["network", "protect"], str]] = MappingProxyType(
    {"network": "11.1.65", "protect": "7.4.119"}
)
"""The release of each console app siteline was modeled on.

The version `api.info.get()` reports as `application_version`. siteline works
with other releases that keep the same Integration API; fields a newer
release adds are dropped until siteline declares them (see
`siteline.network.models`). Network's was tested against a real console;
Protect's only against its spec's own examples.
"""

__all__ = ["NETWORK_VERSIONS", "__version__"]

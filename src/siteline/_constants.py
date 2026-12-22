"""Values every API's clients share: addresses, timeouts, retries and hints.

Ubiquiti's cloud, `api.ui.com`, serves Site Manager and the connector to
each console; the console serves its apps, Network among them, under
`/proxy/{app}/integration/v1`.
"""

from clientx import Retry
from clientx.tools import ToolOptions

from siteline._version import __version__

USER_AGENT = f"siteline/{__version__}"

# --- Ubiquiti's cloud ---------------------------------------------------------
CLOUD_URL = "https://api.ui.com/v1"
# A console's apps, through the cloud: add the app's path, `APP_PATH`.
CONNECTOR_URL = CLOUD_URL + "/connector/consoles/{console_id}"
CLOUD_TIMEOUT = 30.0
# The connector's 429 means the request wasn't passed on, so even a POST is
# safe to send again after its Retry-After. A read error isn't retried: the
# console may have acted on it.
CONNECTOR_RETRY = Retry(
    total=3,
    status=3,
    read=0,
    allowed_methods=frozenset({"GET", "POST", "PUT", "PATCH", "DELETE"}),
    retry_after_max=30.0,
)

# --- The console --------------------------------------------------------------
# An app's Integration API on the console, such as `app="network"`.
APP_PATH = "/proxy/{app}/integration/v1"
LOCAL_TIMEOUT = 10.0
INSECURE = (
    "verify=False: the console's certificate isn't checked, so anyone on the network path can read the API key, "
    "which can reconfigure the network. Pin the console's key instead: `siteline trust HOST`."
)

# --- Tool hints ---------------------------------------------------------------
# As MCP defines them: an overwrite or a restart is destructive, though it
# deletes no data, and a call that does more when repeated isn't idempotent.
ADDS = ToolOptions(read_only=False, destructive=False, idempotent=False)
CHANGES = ToolOptions(read_only=False, destructive=True, idempotent=True)
# A POST that only reads, such as Site Manager's ISP metrics query.
READS = ToolOptions(read_only=True, destructive=False, idempotent=True)

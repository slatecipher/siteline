# Errors

siteline raises httpx2's errors for what goes wrong on the way, and ClientX's `StatusError` for an error the console sends.

## Knowing what failed

To handle a failure, catch the error for its cause:

| Raised | When |
|---|---|
| `clientx.StatusError` | The console or connector answered 4xx or 5xx. It's an `httpx2.HTTPStatusError`. |
| `httpx2.ConnectError` | siteline couldn't connect, or the console's key didn't match the pin. |
| `httpx2.TimeoutException` | No answer came in time. |
| `ValueError` | An argument was out of range, such as `limit=500`. Nothing was sent. |
| `LookupError` | `sites.default()` or `sites.find()` found no site. |

A failed pin is an `ssl.SSLCertVerificationError` inside the `ConnectError`. Its message names the key the console showed.

## Reading the console's reason

To act on why the console refused a request, pass the `StatusError` to `api_error()`, from `siteline.network`, and match on what it returns:

<!-- docs_src/errors/handle.py -->
```python
import os
from uuid import UUID

from clientx import StatusError
from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network import api_error
from siteline.network.models import ApiError, ConnectorError, ConsoleError

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    try:
        api.devices.get(site.id, UUID(int=0))
    except StatusError as error:
        match api_error(error):
            case ApiError(code="api.resource-not-found"):
                print("No such device")
            case ApiError(message=message, request_id=request_id):
                print(f"UniFi Network said: {message} (request {request_id})")
            case ConsoleError():
                print("The console refused the API key")
            case ConnectorError(http_status_code=429):
                print("Too many requests through the cloud connector")
            case _:
                raise
```

Three layers can answer, each in its own shape:

- **UniFi Network refused the request.** Most errors come from it, with a `code` and a `message`.
  - Model: `ApiError`.
  - Codes: `api.resource-not-found`, `api.request.invalid-filter`, `api.request.argument-type-mismatch`.
- **The API key was missing or wrong.** UniFi OS answered 401, so the request never reached UniFi Network. A Site Manager key works only through the cloud.
  - Model: `ConsoleError`.
- **The cloud connector failed.** A 429 means the console's 100 requests a minute are used up. A 408 or 5xx means the console didn't answer through it.
  - Model: `ConnectorError`.
- **Something else answered,** such as a proxy's HTML page. `api_error()` returns `None`.

## Answers to expect

Some requests fail in ways worth knowing ahead:

- **`networks.references()`** has been seen to answer 500 for the default network, on UniFi Network 11.1.61.
- **`firewall_policies.get_order()`** needs both zones, and answers 400 without them.
- **A `site_id` of `default`** gets a 400. Pass `api.sites.default().id`.

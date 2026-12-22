# Hotspot webhooks

The Hotspot can call your own server. It sends webhooks when a guest signs in, when their access ends, and when they get a personal WiFi password. External Authorization asks whether a guest may go online.

## Handling the Hotspot's requests

To answer the Hotspot from your web framework, pass `siteline.network.webhooks` the request's raw body and its `X-UniFi-Signature` header:

<!-- docs_src/webhooks/handler.py -->
```python
import os

from siteline.network.webhooks import (
    Approval,
    GuestSignedIn,
    GuestVerify,
    SignatureError,
    parse,
    verify,
)

SECRET = os.environ["UNIFI_WEBHOOK_SECRET"]  # the whsec_... secret on the Hotspot page
ROOMS = {"101", "102", "201"}


def handle(body: bytes, signature: str) -> tuple[int, bytes]:
    """Answer one request: its raw body and its X-UniFi-Signature header."""
    try:
        verify(SECRET, signature, body)
    except SignatureError:
        return 401, b""
    match parse(body):
        case GuestVerify(guest=guest):
            approved = guest.room_number in ROOMS
            return 200, Approval(approved=approved, data_limit_mb=2048).to_json()
        case GuestSignedIn(guest=guest, voucher_code=code):
            print(f"{guest.mac} signed in with voucher {code}")
            return 200, b""
        case _:
            return 200, b""  # reply 2xx to events you don't handle
```

- **`verify()`** checks the signature, and that it's under 5 minutes old. Pass the body exactly as received.
- **`parse()`** returns the event as a model, or `OtherEvent` for one siteline doesn't know.
  - Events: `GuestSignedIn`, `AccessEnded`, `PersonalWifiPasswordCreated`, `GuestVerify`, `TestEvent`.
- **`Approval`** answers `guest.verify`. It refuses limits out of range, which the console would treat as a rejection.

siteline has no server of its own.

> [!NOTE]
> Webhooks are retried, so one can arrive late or twice. Drop a repeat by its whole body, and keep each guest's event with the newest `sent_at`. This follows UniFi's docs: siteline hasn't checked the signature against a console yet.

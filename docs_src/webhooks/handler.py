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

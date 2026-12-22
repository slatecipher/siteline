"""Receive the Hotspot's webhooks and External Authorization requests.

The console POSTs JSON to a URL set on the Hotspot page: events such as a
guest signing in, and `guest.verify`, which asks whether a guest may go
online. siteline makes no server: hand it the request's raw body and its
`X-UniFi-Signature` header from whichever web framework you use.

Example:
    from siteline.network.webhooks import Approval, GuestVerify, parse, verify

    def handle(body: bytes, signature: str) -> bytes | None:
        verify(secret, signature, body)  # raises SignatureError
        match parse(body):
            case GuestVerify(guest=guest) if guest.room_number in rooms:
                return Approval(approved=True).to_json()
            case GuestVerify():
                return Approval(approved=False).to_json()
            case _:
                return None  # any 2xx reply will do

Reply `2xx` to events you don't handle: new ones may come to the same URL.
The signing scheme is as UniFi's docs describe it; siteline hasn't checked
it against a console yet.
"""

import hashlib
import hmac
import time
from typing import Annotated, Any, Literal, cast

from pydantic import BaseModel, ConfigDict, Discriminator, Field, Tag, TypeAdapter

__all__ = [
    "AccessEnded",
    "Approval",
    "Event",
    "Guest",
    "GuestSignedIn",
    "GuestVerify",
    "SignatureError",
    "OtherEvent",
    "PersonalWifiPasswordCreated",
    "TestEvent",
    "parse",
    "verify",
]


class SignatureError(ValueError):
    """The request isn't signed with the secret, or the signature is too old."""


def verify(secret: str, signature: str, body: bytes, *, tolerance: float = 300, now: float | None = None) -> None:
    """Check that the console signed this request, recently.

    The signature is `HMAC-SHA256(secret, "<t>.<body>")`, in hex, sent as
    `X-UniFi-Signature: t=<unix seconds>,v1=<hex>`.

    Args:
        secret: The `whsec_...` secret from the Hotspot page, all of it.
        signature: The `X-UniFi-Signature` header.
        body: The request's body, exactly as received: before any JSON
            parsing, which would change it.
        tolerance: How old, or how far in the future, `t` may be, in seconds.
        now: The time to compare `t` with; the current time by default.

    Raises:
        SignatureError: When the header is missing parts, `t` is out of
            tolerance, or no `v1` matches.
    """
    parts: dict[str, list[str]] = {}
    for item in signature.split(","):
        key, sep, value = item.strip().partition("=")
        if sep:
            parts.setdefault(key, []).append(value)
    try:
        timestamp = int(parts["t"][0])
    except (KeyError, ValueError):
        raise SignatureError("The X-UniFi-Signature header has no timestamp (t=).") from None
    if abs((time.time() if now is None else now) - timestamp) > tolerance:
        raise SignatureError(f"The signature's timestamp is more than {tolerance:g} seconds off.")
    expected = hmac.new(secret.encode(), f"{timestamp}.".encode() + body, hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, candidate) for candidate in parts.get("v1", [])):
        raise SignatureError("The signature doesn't match: wrong secret, or the body changed.")


class _Message(BaseModel):
    # Undeclared fields are dropped, as in `siteline.network.models`: an event
    # siteline doesn't know yet keeps its `event`, `site_id` and `sent_at`.
    model_config = ConfigDict(frozen=True)


class Guest(_Message):
    """The guest an event is about; fields not collected are `None`."""

    mac: str = Field(description="The guest device's MAC address.")
    email: str | None = None
    first_name: str | None = None
    last_name: str | None = None
    room_number: str | None = None
    marketing_opt_in: bool | None = None
    custom_fields: dict[str, Any] | None = Field(
        default=None, description="External Authorization's custom fields, by field ID."
    )


class _Event(_Message):
    site_id: str = Field(description="The site's ID.")
    sent_at: int = Field(description="When the event happened, in Unix seconds; the same on retries.")


class GuestSignedIn(_Event):
    """`guest.signed_in`: a guest signed in on the portal."""

    event: Literal["guest.signed_in"] = "guest.signed_in"
    guest: Guest
    access_point_mac: str | None = None
    ssid: str | None = None
    authorized_by: str | None = Field(default=None, description="How, such as `voucher`.")
    authorized_at: int | None = None
    expires_at: int | None = None
    voucher_code: str | None = Field(default=None, description="Sent only while signing is on.")
    voucher_name: str | None = None


class AccessEnded(_Event):
    """`guest.access_ended`: a guest's access ended."""

    event: Literal["guest.access_ended"] = "guest.access_ended"
    guest: Guest
    reason: str | None = Field(default=None, description="`expired`, `data_limit_reached` or `unauthorized`.")
    authorized_by: str | None = None
    authorized_at: int | None = None
    ended_at: int | None = None


class PersonalWifiPasswordCreated(_Event):
    """`personal_wifi_password.created`: a guest got a WiFi password."""

    event: Literal["personal_wifi_password.created"] = "personal_wifi_password.created"
    guest: Guest
    ssid: str | None = None
    password: str | None = Field(default=None, description="Left out when the guest chose it.")
    chosen_by_guest: bool | None = None
    previous_password_replaced: bool | None = None
    expires_at: int | None = None


class GuestVerify(_Event):
    """`guest.verify`: External Authorization asks if a guest may go online.

    Answer with an `Approval`, within the configured timeout (60 seconds by
    default).
    """

    event: Literal["guest.verify"] = "guest.verify"
    guest: Guest
    access_point_mac: str | None = None
    ssid: str | None = None


class TestEvent(_Event):
    """`test`: sent by the Test button on the Hotspot page."""

    __test__ = False  # Not a test class, to pytest.

    event: Literal["test"] = "test"


class OtherEvent(_Event):
    """An event siteline doesn't know yet: its name, site and time."""

    event: str


def _event_tag(value: object) -> str:
    known = {"guest.signed_in", "guest.access_ended", "personal_wifi_password.created", "guest.verify", "test"}
    event: object = (
        cast("dict[str, object]", value).get("event") if isinstance(value, dict) else getattr(value, "event", None)
    )
    return event if isinstance(event, str) and event in known else "other"


type Event = Annotated[
    Annotated[GuestSignedIn, Tag("guest.signed_in")]
    | Annotated[AccessEnded, Tag("guest.access_ended")]
    | Annotated[PersonalWifiPasswordCreated, Tag("personal_wifi_password.created")]
    | Annotated[GuestVerify, Tag("guest.verify")]
    | Annotated[TestEvent, Tag("test")]
    | Annotated[OtherEvent, Tag("other")],
    Discriminator(_event_tag),
]
"""A webhook's body, by its `event`; `OtherEvent` for an unknown one."""

_EVENT: TypeAdapter[Event] = TypeAdapter(Event)


def parse(body: bytes | str) -> Event:
    """Decode a webhook's body into its event's model.

    Verify the signature first: `parse` trusts the body.

    Raises:
        pydantic.ValidationError: When the body isn't an event.
    """
    return _EVENT.validate_json(body)


class Approval(BaseModel):
    """The answer to a `guest.verify` request.

    Every limit is optional; one left out means no limit. Values out of
    range make the console treat the answer as a rejection, so siteline
    refuses them here.
    """

    model_config = ConfigDict(frozen=True)

    approved: bool = Field(description="Whether the guest may go online.")
    expires_at: int | None = Field(
        default=None, description="When access ends, in Unix seconds; the Hotspot's usual duration if left out."
    )
    rate_limit_up_kbps: int | None = Field(default=None, ge=2, le=100_000, description="Upload speed limit.")
    rate_limit_down_kbps: int | None = Field(default=None, ge=2, le=100_000, description="Download speed limit.")
    data_limit_mb: int | None = Field(default=None, ge=1, le=1_048_576, description="Data the guest may use.")
    personal_wifi_vlan: int | None = Field(
        default=None, ge=1, le=4094, description="The VLAN for the guest's personal WiFi password."
    )

    def to_json(self) -> bytes:
        """Return the reply's JSON body, without the fields left out."""
        return self.model_dump_json(exclude_none=True).encode()

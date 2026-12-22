import hashlib
import hmac
import json

import pytest
from pydantic import ValidationError

from siteline.network.webhooks import (
    AccessEnded,
    Approval,
    GuestSignedIn,
    GuestVerify,
    OtherEvent,
    PersonalWifiPasswordCreated,
    SignatureError,
    TestEvent,
    parse,
    verify,
)

SECRET = "whsec_test"
T = 1793197902
SITE = "59fe2095-8b3b-4886-a7b9-dd71f78517ef"


def sign(body: bytes, t: int = T, secret: str = SECRET) -> str:
    return f"t={t},v1={hmac.new(secret.encode(), f'{t}.'.encode() + body, hashlib.sha256).hexdigest()}"


BODY = json.dumps({"event": "test", "site_id": SITE, "sent_at": T}).encode()


def test_a_good_signature_passes() -> None:
    verify(SECRET, sign(BODY), BODY, now=T + 10)


def test_a_rotation_may_send_two_signatures() -> None:
    verify(SECRET, sign(BODY, secret="old") + "," + sign(BODY).split(",")[1], BODY, now=T)


@pytest.mark.parametrize(
    ("signature", "body", "now", "message"),
    [
        (sign(BODY), BODY + b" ", T, "doesn't match"),
        (sign(BODY, secret="other"), BODY, T, "doesn't match"),
        (sign(BODY), BODY, T + 3600, "seconds off"),
        (sign(BODY), BODY, T - 3600, "seconds off"),
        ("v1=abc", BODY, T, "no timestamp"),
        ("t=soon,v1=abc", BODY, T, "no timestamp"),
        ("", BODY, T, "no timestamp"),
    ],
)
def test_bad_signatures_are_refused(signature: str, body: bytes, now: int, message: str) -> None:
    with pytest.raises(SignatureError, match=message):
        verify(SECRET, signature, body, now=now)


def test_the_clock_is_now_by_default() -> None:
    with pytest.raises(SignatureError, match="seconds off"):
        verify(SECRET, sign(BODY, t=0), BODY)


@pytest.mark.parametrize(
    ("event", "kind"),
    [
        ({"event": "guest.signed_in", "guest": {"mac": "ba:42:8b:0d:f4:9c"}, "voucher_code": "462"}, GuestSignedIn),
        ({"event": "guest.access_ended", "guest": {"mac": "m"}, "reason": "expired"}, AccessEnded),
        ({"event": "personal_wifi_password.created", "guest": {"mac": "m"}, "password": "p"},
         PersonalWifiPasswordCreated),
        ({"event": "guest.verify", "guest": {"mac": "m", "custom_fields": {"student_id": "S1"}}}, GuestVerify),
        ({"event": "test"}, TestEvent),
        ({"event": "guest.levitated", "guest": {"mac": "m"}}, OtherEvent),
    ],
)  # fmt: skip
def test_events_parse_to_their_model(event: dict[str, object], kind: type) -> None:
    parsed = parse(json.dumps({**event, "site_id": SITE, "sent_at": T}))
    assert isinstance(parsed, kind)
    assert parsed.event == event["event"]


def test_a_body_that_isnt_an_event_is_refused() -> None:
    with pytest.raises(ValidationError):
        parse(b'{"site_id": "x"}')


def test_approvals() -> None:
    assert Approval(approved=True).to_json() == b'{"approved":true}'
    limited = Approval(approved=True, rate_limit_down_kbps=10000, data_limit_mb=500)
    assert json.loads(limited.to_json()) == {"approved": True, "rate_limit_down_kbps": 10000, "data_limit_mb": 500}


@pytest.mark.parametrize("limits", [{"rate_limit_up_kbps": 1}, {"data_limit_mb": 0}, {"personal_wifi_vlan": 4095}])
def test_approvals_out_of_range_are_refused(limits: dict[str, int]) -> None:
    with pytest.raises(ValidationError):
        Approval(approved=True, **limits)  # pyright: ignore[reportArgumentType]

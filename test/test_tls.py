"""Trusting a console's certificate, against a real TLS server on 127.0.0.1.

Each test starts a TLS server in a thread with a generated certificate and
connects through the real clients and httpx2's real transports, sync and
async. The server records what it received, so a refused connection can be
shown to have carried no request, and so no API key.
"""

import base64
import hashlib
import ssl
import subprocess
from collections.abc import Callable
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import pytest
from cryptography import x509
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.asymmetric import ec
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat
from cryptography.x509.oid import NameOID

import siteline._tls
from siteline import ApiKey, AsyncUniFiNetwork, UniFiNetwork, console_certificate, console_key, key_pin
from siteline._cli.trust import common_name
from siteline._tls import _expiry, _normal_pin  # pyright: ignore[reportPrivateUsage]

DATA = Path(__file__).resolve().parent / "data"


# conftest.py's `tls_server`: start(certificate, key) -> Server, with `port`
# and `connections()`.
type StartServer = Callable[[str, str], Any]


def der(name: str) -> bytes:
    return ssl.PEM_cert_to_DER_cert((DATA / name).read_text())


PIN = key_pin(der("console.pem"))


def test_the_pin_is_what_openssl_computes() -> None:
    spki = subprocess.run(
        ["openssl", "pkey", "-in", str(DATA / "console.key"), "-pubout", "-outform", "DER"],
        check=True, capture_output=True,
    ).stdout  # fmt: skip
    assert PIN == base64.b64encode(hashlib.sha256(spki).digest()).decode()


def test_a_renewed_certificate_keeps_the_pin_and_an_impostor_doesnt() -> None:
    assert key_pin(der("renewed.pem")) == PIN
    assert der("renewed.pem") != der("console.pem")
    assert key_pin(der("impostor.pem")) != PIN


@pytest.mark.parametrize("certificate", ["console.pem", "renewed.pem"])
def test_the_same_key_is_trusted(certificate: str, tls_server: StartServer) -> None:
    server = tls_server(certificate, "console.key")
    with UniFiNetwork.local("127.0.0.1", port=server.port, auth=ApiKey("key"), verify=console_key(PIN)) as api:
        assert api.info.get().application_version == "10.0.0"
    (request,) = server.connections()
    assert request.startswith(b"GET /proxy/network/integration/v1/info ")
    assert b"x-api-key: key" in request.lower()


def test_an_impostor_is_refused_before_the_request(tls_server: StartServer) -> None:
    server = tls_server("impostor.pem", "impostor.key")
    with (
        UniFiNetwork.local("127.0.0.1", port=server.port, auth=ApiKey("key"), verify=console_key(PIN)) as api,
        pytest.raises(Exception, match="doesn't match the pin"),
    ):
        api.info.get()
    assert server.connections() == [b""]  # connected, then sent nothing: no API key


@pytest.mark.anyio
@pytest.mark.parametrize("certificate", ["console.pem", "renewed.pem"])
async def test_async_the_same_key_is_trusted(certificate: str, tls_server: StartServer) -> None:
    server = tls_server(certificate, "console.key")
    async with AsyncUniFiNetwork.local(
        "127.0.0.1", port=server.port, auth=ApiKey("key"), verify=console_key(PIN)
    ) as api:
        assert (await api.info.get()).application_version == "10.0.0"
    (request,) = server.connections()
    assert b"x-api-key: key" in request.lower()


@pytest.mark.anyio
async def test_async_an_impostor_is_refused_before_the_request(tls_server: StartServer) -> None:
    server = tls_server("impostor.pem", "impostor.key")
    async with AsyncUniFiNetwork.local(
        "127.0.0.1", port=server.port, auth=ApiKey("key"), verify=console_key(PIN)
    ) as api:
        with pytest.raises(Exception, match="doesn't match the pin"):
            await api.info.get()
    assert server.connections() == [b""]


def test_the_default_check_refuses_a_self_signed_console(tls_server: StartServer) -> None:
    server = tls_server("console.pem", "console.key")
    with (
        UniFiNetwork.local("127.0.0.1", port=server.port, auth=ApiKey("key")) as api,
        pytest.raises(Exception, match="CERTIFICATE_VERIFY_FAILED"),
    ):
        api.info.get()
    assert server.connections() == [b""]


def test_console_certificate_trusts_that_certificate(tls_server: StartServer) -> None:
    # Python 3.13+ sets VERIFY_X509_STRICT, which refuses this certificate
    # (no basicConstraints, like a console's); console_certificate clears it,
    # and skips the name check, as the address isn't in its names.
    server = tls_server("console.pem", "console.key")
    context = console_certificate(DATA / "console.pem")
    assert not context.verify_flags & ssl.VERIFY_X509_STRICT
    assert not context.check_hostname
    with UniFiNetwork.local("127.0.0.1", port=server.port, auth=ApiKey("key"), verify=context) as api:
        assert api.info.get().application_version == "10.0.0"


@pytest.mark.parametrize("form", ["path", "text", "bytes"])
def test_console_certificate_takes_a_path_or_pem(form: str) -> None:
    path = DATA / "console.pem"
    value = {"path": path, "text": path.read_text(), "bytes": path.read_bytes()}[form]
    assert isinstance(console_certificate(value), ssl.SSLContext)


def test_console_certificate_refuses_an_impostor(tls_server: StartServer) -> None:
    server = tls_server("impostor.pem", "impostor.key")
    context = console_certificate(DATA / "console.pem")
    with (
        UniFiNetwork.local("127.0.0.1", port=server.port, auth=ApiKey("key"), verify=context) as api,
        pytest.raises(Exception, match="CERTIFICATE_VERIFY_FAILED"),
    ):
        api.info.get()
    assert server.connections() == [b""]


def test_verify_false_warns(tls_server: StartServer) -> None:
    server = tls_server("impostor.pem", "impostor.key")
    with pytest.warns(UserWarning, match="anyone on the network path can read the API key"):
        api = UniFiNetwork.local("127.0.0.1", port=server.port, auth=ApiKey("key"), verify=False)
    with api:
        assert api.info.get().application_version == "10.0.0"


@pytest.mark.parametrize(
    "pin",
    [
        PIN,
        f"sha256/{PIN}",
        f"sha256//{PIN}",
        base64.b64decode(PIN).hex(),
        base64.b64decode(PIN).hex(":").upper(),
    ],
)
def test_pins_in_every_form(pin: str) -> None:
    assert _normal_pin(pin) == PIN


@pytest.mark.parametrize("pin", ["", "abc", "sha256/AAAA", "x" * 44])
def test_bad_pins_are_refused(pin: str) -> None:
    with pytest.raises(ValueError, match="Not a SHA-256 key pin"):
        console_key(pin)


def test_expiry() -> None:
    assert _expiry(der("console.pem")) == "2036-12-11"
    assert _expiry(b"\x30\x03\x02\x01\x00") == "unknown"


@pytest.mark.parametrize("data", [b"", b"\x30\x05\x30\x03", b"\x30\x02\x30\x00"])
def test_key_pin_refuses_what_isnt_a_certificate(data: bytes) -> None:
    with pytest.raises(ValueError, match="certificate"):
        key_pin(data)


def test_console_certificate_refuses_a_renewed_certificate(tls_server: StartServer) -> None:
    # Same key, same name, but another certificate: the key pin trusts it,
    # the certificate doesn't. Why siteline's docs lead with the key pin.
    server = tls_server("renewed.pem", "console.key")
    context = console_certificate(DATA / "console.pem")
    with (
        UniFiNetwork.local("127.0.0.1", port=server.port, auth=ApiKey("key"), verify=context) as api,
        pytest.raises(Exception, match="CERTIFICATE_VERIFY_FAILED"),
    ):
        api.info.get()
    assert server.connections() == [b""]


def _self_signed(*extensions: x509.ExtensionType, name: str | None = "impostor") -> bytes:
    key = ec.generate_private_key(ec.SECP256R1())
    subject = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, name)] if name else [])
    now = datetime.now(UTC)
    builder = (
        x509.CertificateBuilder()
        .subject_name(subject)
        .issuer_name(subject)
        .public_key(key.public_key())
        .serial_number(1)
        .not_valid_before(now)
        .not_valid_after(now + timedelta(days=1))
    )
    for extension in extensions:
        builder = builder.add_extension(extension, critical=False)
    return builder.sign(key, hashes.SHA256()).public_bytes(Encoding.DER)


def test_the_console_key_in_an_extension_doesnt_take_its_pin() -> None:
    console = x509.load_der_x509_certificate(der("console.pem")).public_key()
    spki = console.public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)
    planted = _self_signed(x509.UnrecognizedExtension(x509.ObjectIdentifier("1.3.6.1.4.1.55555.1"), spki))
    assert key_pin(planted) != PIN


def test_common_name_of_a_certificate_without_one() -> None:
    assert common_name(_self_signed(name=None)) == "unknown"
    assert common_name(_self_signed()) == "impostor"


def test_key_pin_of_a_key_cryptography_cant_read(monkeypatch: pytest.MonkeyPatch) -> None:
    class Unreadable:
        def public_key(self) -> None:
            raise UnsupportedAlgorithm("an unknown key")

    monkeypatch.setattr(siteline._tls, "_certificate", lambda _: Unreadable())  # pyright: ignore[reportPrivateUsage]
    with pytest.raises(ValueError, match="Can't read the certificate's key: an unknown key"):
        key_pin(b"")

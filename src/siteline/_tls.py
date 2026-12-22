"""Trusting a console's own certificate: by its key, or by the certificate.

A UniFi console serves a self-signed certificate, so the default check
refuses it. Rather than turning the check off, which hands the API key to
anyone on the path, trust that console's certificate:

- `console_key(pin)`: its public key, by SHA-256 (the pin `siteline trust`
  prints). A renewed certificate for the same key is still trusted.
- `console_certificate(pem)`: that one certificate, until it's replaced.

Each returns an `ssl.SSLContext` to pass as `verify=`.
"""

import base64
import binascii
import hashlib
import re
import ssl
from os import PathLike
from pathlib import Path

from cryptography import x509
from cryptography.exceptions import UnsupportedAlgorithm
from cryptography.hazmat.primitives.serialization import Encoding, PublicFormat

__all__ = ["console_certificate", "console_key", "key_pin"]

_PREFIX = re.compile(r"^sha256//?", re.IGNORECASE)


def _certificate(der: bytes) -> x509.Certificate:
    """Parse a DER certificate, raising `ValueError` if it isn't one."""
    try:
        return x509.load_der_x509_certificate(der)
    except ValueError as error:
        raise ValueError("Not a certificate.") from error


def key_pin(der: bytes) -> str:
    """Return the pin of a DER certificate's public key: its SHA-256, in base64.

    That's the SubjectPublicKeyInfo's digest, as `curl --pinnedpubkey` and
    `openssl pkey -pubin -outform DER | openssl dgst -sha256 -binary | base64`
    compute it.

    Raises:
        ValueError: If `der` isn't a certificate, or its key is of a kind
            `cryptography` can't read.
    """
    try:
        key = _certificate(der).public_key()
    except UnsupportedAlgorithm as error:
        raise ValueError(f"Can't read the certificate's key: {error}") from error
    spki = key.public_bytes(Encoding.DER, PublicFormat.SubjectPublicKeyInfo)
    digest = hashlib.sha256(spki).digest()
    return base64.b64encode(digest).decode()


def _expiry(der: bytes) -> str:
    """Return when a DER certificate expires, as a date, or `unknown`."""
    try:
        certificate = _certificate(der)
    except ValueError:
        return "unknown"
    expires = certificate.not_valid_after_utc
    return expires.date().isoformat()


def _normal_pin(pin: str) -> str:
    """Return `pin` as base64, from base64 or hex, with or without `sha256/`.

    Raises:
        ValueError: If it isn't a SHA-256 digest.
    """
    text = _PREFIX.sub("", pin.strip())
    try:
        digest = bytes.fromhex(text.replace(":", "")) if re.fullmatch(r"[0-9A-Fa-f:]{64,95}", text) else b""
        digest = digest or base64.b64decode(text, validate=True)
    except (binascii.Error, ValueError):
        digest = b""
    if len(digest) != 32:
        raise ValueError(f"Not a SHA-256 key pin: {pin!r}. `siteline trust HOST` prints the console's.")
    return base64.b64encode(digest).decode()


def _check(der: bytes | None, pin: str) -> None:
    """Raise `ssl.SSLCertVerificationError` unless the key has `pin`."""
    if der is None:
        raise ssl.SSLCertVerificationError(1, "The console sent no certificate.")
    seen = key_pin(der)
    if seen != pin:
        raise ssl.SSLCertVerificationError(
            1,
            f"The console's key doesn't match the pin: its key pin is {seen} (certificate expiring "
            f"{_expiry(der)}), not {pin}. If you replaced or renewed its certificate, check it and run "
            "`siteline trust HOST` again; otherwise, something may be intercepting the connection.",
        )


def console_key(pin: str) -> ssl.SSLContext:
    """Trust the console whose certificate has this public key, and no other.

    The pin is the SHA-256 of the certificate's public key, in base64, as
    `siteline trust HOST` prints it (`sha256/` before it, and hex, work too).
    A renewed certificate for the same key keeps working; a new key fails
    with `ssl.SSLCertVerificationError`, before the request, and so the API
    key, is sent.

    The certificate's chain, name and dates aren't checked: the key is. The
    console is usually reached by an address its certificate doesn't name.

    Raises:
        ValueError: If `pin` isn't a SHA-256 digest.
    """
    expected = _normal_pin(pin)

    class _PinnedSocket(ssl.SSLSocket):
        def do_handshake(self, block: bool = False) -> None:
            super().do_handshake(block)
            _check(self.getpeercert(binary_form=True), expected)

    class _PinnedObject(ssl.SSLObject):
        def do_handshake(self) -> None:
            super().do_handshake()
            _check(self.getpeercert(binary_form=True), expected)

    context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    context.check_hostname = False
    context.verify_mode = ssl.CERT_NONE  # The pin is the check, right after the handshake.
    context.sslsocket_class = _PinnedSocket
    context.sslobject_class = _PinnedObject
    return context


def console_certificate(certificate: str | bytes | PathLike[str]) -> ssl.SSLContext:
    """Trust this one certificate, the console's own, until it's replaced.

    `certificate` is the PEM text, or a path to a PEM file. The name isn't
    checked, as the console is usually reached by an address its certificate
    doesn't name, and Python 3.13's strict checks are relaxed, as a UniFi
    console's certificate lacks the extensions they require. A renewed
    certificate isn't trusted, even for the same key: prefer `console_key`.
    """
    if isinstance(certificate, bytes):
        pem = certificate.decode()
    elif isinstance(certificate, str) and "-----BEGIN" in certificate:
        pem = certificate
    else:
        pem = Path(certificate).read_text()
    context = ssl.create_default_context(cadata=pem)
    context.check_hostname = False
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context

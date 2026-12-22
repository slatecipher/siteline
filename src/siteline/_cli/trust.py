"""`siteline trust`, which prints a console's key pin, to pin it.

It connects without checking the certificate, since that's what it's for,
and closes the connection after the handshake: it sends no request, and so
no API key.
"""

import hashlib
import ssl

import click
from cryptography.x509.oid import NameOID

from siteline._tls import _certificate, _expiry, key_pin  # pyright: ignore[reportPrivateUsage]


def fetch_certificate(host: str, port: int = 443, timeout: float = 10.0) -> bytes:
    """Return the DER certificate a TLS server presents, sending nothing.

    Raises:
        OSError: If the server can't be reached, or the handshake fails.
    """
    pem = ssl.get_server_certificate((host, port), timeout=timeout)  # unchecked: it's shown to check by eye
    return ssl.PEM_cert_to_DER_cert(pem)


def common_name(der: bytes) -> str:
    """Return a DER certificate's subject common name, or `unknown`."""
    try:
        names = _certificate(der).subject.get_attributes_for_oid(NameOID.COMMON_NAME)
    except ValueError:
        return "unknown"
    return str(names[0].value) if names else "unknown"


def fingerprint(der: bytes) -> str:
    """Return a certificate's SHA-256 fingerprint, as colon-separated hex."""
    digest = hashlib.sha256(der).digest()
    return ":".join(f"{byte:02X}" for byte in digest)


def show_certificate(host: str, port: int) -> bytes:
    """Fetch a console's certificate, print what identifies it, return it."""
    der = fetch_certificate(host, port)
    click.echo(f"Console:      {host}:{port}")
    click.echo(f"Subject:      CN={common_name(der)}")
    click.echo(f"Expires:      {_expiry(der)}")
    click.echo(f"Fingerprint:  SHA256 {fingerprint(der)}")
    click.echo(f"Key pin:      {key_pin(der)}")
    return der


@click.command(name="trust")
@click.argument("host")
@click.option("--port", type=click.IntRange(1, 65535), default=443, show_default=True, help="The console's port.")
def trust_command(host: str, port: int) -> None:
    """Print a console's certificate key pin, to trust it with.

    It fetches HOST's certificate without checking it and sends nothing. Make
    sure it's your console's, by its fingerprint (the console shows its
    certificate in UniFi OS's settings) or because you trust the network
    you're on, then pass the pin as verify=console_key(PIN), or set
    UNIFI_KEY_PIN for siteline --env. siteline setup saves it for you.
    """
    show_certificate(host.strip("[]"), port)
    click.echo("\nTo trust it: verify=console_key(PIN), UNIFI_KEY_PIN=PIN with --env, or siteline setup.")

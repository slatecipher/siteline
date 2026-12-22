"""Fixtures for the live tests: a client for a real console.

The variables are read when this module is imported, before the root
conftest's session fixture unsets them for the other tests.

The detail tests are parametrized over every item the console has: one test
per device, client, network, WiFi network, zone and firewall policy. The
items are listed while pytest collects the tests, through the same client
the tests get.
"""

import os
from collections.abc import Callable, Iterable
from functools import cache
from typing import Any
from uuid import UUID

import pytest

from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network.models import SiteOverview

HOST = os.environ.get("UNIFI_HOST", "")
PORT = os.environ.get("UNIFI_PORT", "")
API_KEY = os.environ.get("UNIFI_API_KEY", "")
KEY_PIN = os.environ.get("UNIFI_KEY_PIN", "")
SITE_MANAGER_KEY = os.environ.get("UNIFI_SITE_MANAGER_KEY", "")


@cache
def live_client() -> UniFiNetwork:
    """The only client the live tests use.

    The tests make GET requests only: nothing stops another method, so a
    live test must never call a write. The console's certificate is checked
    against `UNIFI_KEY_PIN`, or against the system's CAs without one.
    """
    return UniFiNetwork.local(
        HOST,
        port=int(PORT) if PORT else None,
        auth=ApiKey(API_KEY),
        verify=console_key(KEY_PIN) if KEY_PIN else True,
    )


@cache
def default_site() -> SiteOverview:
    return live_client().sites.default()


# Each detail test's parameter, and how to list its items' IDs.
ITEMS: dict[str, Callable[[UniFiNetwork, UUID], Iterable[Any]]] = {
    "device_id": lambda api, site: api.devices.iter(site),
    "client_id": lambda api, site: api.clients.iter(site),
    "network_id": lambda api, site: api.networks.iter(site),
    "wifi_id": lambda api, site: api.wifi.iter(site),
    "zone_id": lambda api, site: api.firewall_zones.iter(site),
    "policy_id": lambda api, site: api.firewall_policies.iter(site),
}


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    for name, lister in ITEMS.items():
        if name in metafunc.fixturenames:
            ids: list[UUID] = []
            if HOST and API_KEY:
                ids = [item.id for item in lister(live_client(), default_site().id)]
            # An ID's last group names the test: short, and unique enough.
            metafunc.parametrize(name, ids, ids=[str(item).rsplit("-", 1)[-1] for item in ids])


def pytest_collection_modifyitems(items: list[pytest.Item]) -> None:
    # Each API's live tests need their own key: Site Manager's only its own.
    skip_network = pytest.mark.skip(reason="Set UNIFI_HOST and UNIFI_API_KEY to run the console's live tests.")
    skip_site_manager = pytest.mark.skip(reason="Set UNIFI_SITE_MANAGER_KEY to run Site Manager's live tests.")
    for item in items:
        if item.path.name == "test_site_manager_live.py":
            if not SITE_MANAGER_KEY:
                item.add_marker(skip_site_manager)
        elif not (HOST and API_KEY):
            item.add_marker(skip_network)


def pytest_sessionfinish() -> None:
    if live_client.cache_info().currsize:
        live_client().close()


@pytest.fixture(scope="session")
def api() -> UniFiNetwork:
    """The live client: see `live_client`."""
    return live_client()


@pytest.fixture(scope="session")
def site() -> SiteOverview:
    """The console's default site."""
    return default_site()

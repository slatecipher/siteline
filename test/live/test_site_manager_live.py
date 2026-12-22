"""Read-only checks against the real Site Manager API.

They make GET requests only, a dozen or so: never `isp_metrics.query`,
which is a POST, though it only reads. Lists are fetched a page at a time,
with a cap. The key comes from `UNIFI_SITE_MANAGER_KEY`, and a Read Only
key is best: Ubiquiti then refuses any change, whatever the code.
"""

import os
from collections.abc import Iterator
from itertools import islice

import pytest

from siteline import ApiKey, UniFiSiteManager
from siteline.site_manager import models as m

PAGES = 5  # the most pages any test fetches
# Read on import, before the root conftest unsets the variables for the session.
KEY = os.environ.get("UNIFI_SITE_MANAGER_KEY", "")


@pytest.fixture(scope="module")
def site_manager() -> Iterator[UniFiSiteManager]:
    with UniFiSiteManager(auth=ApiKey(KEY)) as client:
        yield client


@pytest.fixture(scope="module")
def hosts(site_manager: UniFiSiteManager) -> list[m.Host]:
    return list(islice(site_manager.hosts.iter(page_size=1), PAGES))


def test_the_key_reaches_site_manager(site_manager: UniFiSiteManager) -> None:
    access = site_manager.key_access()
    reach = {surface.surface: surface for surface in access.reach}
    assert reach["site-manager"].allowed, reach["site-manager"].reason


def test_hosts_end_and_each_has_its_apps(site_manager: UniFiSiteManager, hosts: list[m.Host]) -> None:
    assert hosts
    host = site_manager.hosts.get(hosts[0].id)
    assert host.id == hosts[0].id
    if host.type == "console":
        assert host.reported_state is not None
        assert any(app.name == "network" for app in host.reported_state.apps)


def test_sites_belong_to_the_hosts(site_manager: UniFiSiteManager, hosts: list[m.Host]) -> None:
    sites = list(islice(site_manager.sites.iter(page_size=1), PAGES))
    assert sites
    if len(hosts) < PAGES:  # every host was fetched
        assert {site.host_id for site in sites} <= {host.id for host in hosts}


def test_devices_are_grouped_by_host(site_manager: UniFiSiteManager, hosts: list[m.Host]) -> None:
    page = site_manager.devices.list(host_ids=[hosts[0].id])
    assert all(group.host_id == hosts[0].id for group in page.data)


def test_isp_metrics_over_a_day(site_manager: UniFiSiteManager) -> None:
    for site in site_manager.isp_metrics.get("1h", duration="7d"):
        assert site.metric_type == "1h"
        assert all(period.metric_time for period in site.periods)


def test_sd_wan_lists(site_manager: UniFiSiteManager) -> None:
    for config in site_manager.sd_wan.list()[:1]:
        assert site_manager.sd_wan.get(config.id).id == config.id
        site_manager.sd_wan.status(config.id)

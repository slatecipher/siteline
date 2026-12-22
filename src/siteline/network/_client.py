"""The UniFi Network clients."""

from typing import TYPE_CHECKING

from clientx import AsyncClientX, ClientX
from clientx.lazy import lazy_resource
from httpx2 import AsyncBaseTransport, BaseTransport

from siteline._console import ConsoleApp
from siteline._constants import USER_AGENT
from siteline.network.models._errors import ERROR_MODEL

# Each resource is imported the first time it's used, so `import siteline`
# doesn't set up all of their endpoints: see `lazy_resource`.
if TYPE_CHECKING:
    from siteline.network._resources.acl import AclRules, AsyncAclRules
    from siteline.network._resources.clients import AsyncClients, Clients
    from siteline.network._resources.devices import AsyncDevices, Devices
    from siteline.network._resources.dns import AsyncDnsPolicies, DnsPolicies
    from siteline.network._resources.firewall import (
        AsyncFirewallPolicies,
        AsyncFirewallZones,
        FirewallPolicies,
        FirewallZones,
    )
    from siteline.network._resources.hotspot import AsyncGuests, AsyncVouchers, Guests, Vouchers
    from siteline.network._resources.info import AsyncInfo, Info
    from siteline.network._resources.networks import AsyncNetworks, Networks
    from siteline.network._resources.reference import (
        AsyncCountries,
        AsyncDeviceTags,
        AsyncDpi,
        AsyncRadiusProfiles,
        AsyncWans,
        Countries,
        DeviceTags,
        Dpi,
        RadiusProfiles,
        Wans,
    )
    from siteline.network._resources.sites import AsyncSites, Sites
    from siteline.network._resources.switching import (
        AsyncLags,
        AsyncMcLagDomains,
        AsyncSwitchStacks,
        Lags,
        McLagDomains,
        SwitchStacks,
    )
    from siteline.network._resources.traffic_lists import AsyncTrafficLists, TrafficLists
    from siteline.network._resources.vpn import AsyncVpnServers, AsyncVpnTunnels, VpnServers, VpnTunnels
    from siteline.network._resources.wifi import AsyncWifi, Wifi


class _BaseUniFiNetwork[TransportT: BaseTransport | AsyncBaseTransport](ConsoleApp[TransportT]):
    _app = "network"


class UniFiNetwork(_BaseUniFiNetwork[BaseTransport], ClientX, user_agent=USER_AGENT, error_model=ERROR_MODEL):
    """A client for the UniFi Network API of one console.

    A 4xx or 5xx response raises `clientx.StatusError`, whose `body` is an
    `ApiError`, `ConnectorError` or `ConsoleError`: see
    `siteline.network.api_error`.
    """

    info: "Info" = lazy_resource("siteline.network._resources.info:Info")
    sites: "Sites" = lazy_resource("siteline.network._resources.sites:Sites")
    devices: "Devices" = lazy_resource("siteline.network._resources.devices:Devices")
    device_tags: "DeviceTags" = lazy_resource("siteline.network._resources.reference:DeviceTags")
    clients: "Clients" = lazy_resource("siteline.network._resources.clients:Clients")
    networks: "Networks" = lazy_resource("siteline.network._resources.networks:Networks")
    wans: "Wans" = lazy_resource("siteline.network._resources.reference:Wans")
    wifi: "Wifi" = lazy_resource("siteline.network._resources.wifi:Wifi")
    guests: "Guests" = lazy_resource("siteline.network._resources.hotspot:Guests")
    vouchers: "Vouchers" = lazy_resource("siteline.network._resources.hotspot:Vouchers")
    firewall_zones: "FirewallZones" = lazy_resource("siteline.network._resources.firewall:FirewallZones")
    firewall_policies: "FirewallPolicies" = lazy_resource("siteline.network._resources.firewall:FirewallPolicies")
    acl_rules: "AclRules" = lazy_resource("siteline.network._resources.acl:AclRules")
    dns_policies: "DnsPolicies" = lazy_resource("siteline.network._resources.dns:DnsPolicies")
    traffic_lists: "TrafficLists" = lazy_resource("siteline.network._resources.traffic_lists:TrafficLists")
    lags: "Lags" = lazy_resource("siteline.network._resources.switching:Lags")
    mc_lag_domains: "McLagDomains" = lazy_resource("siteline.network._resources.switching:McLagDomains")
    switch_stacks: "SwitchStacks" = lazy_resource("siteline.network._resources.switching:SwitchStacks")
    vpn_servers: "VpnServers" = lazy_resource("siteline.network._resources.vpn:VpnServers")
    vpn_tunnels: "VpnTunnels" = lazy_resource("siteline.network._resources.vpn:VpnTunnels")
    radius_profiles: "RadiusProfiles" = lazy_resource("siteline.network._resources.reference:RadiusProfiles")
    countries: "Countries" = lazy_resource("siteline.network._resources.reference:Countries")
    dpi: "Dpi" = lazy_resource("siteline.network._resources.reference:Dpi")


class AsyncUniFiNetwork(
    _BaseUniFiNetwork[AsyncBaseTransport],
    AsyncClientX,
    user_agent=USER_AGENT,
    error_model=ERROR_MODEL,
):
    """The async version of `UniFiNetwork`."""

    info: "AsyncInfo" = lazy_resource("siteline.network._resources.info:AsyncInfo")
    sites: "AsyncSites" = lazy_resource("siteline.network._resources.sites:AsyncSites")
    devices: "AsyncDevices" = lazy_resource("siteline.network._resources.devices:AsyncDevices")
    device_tags: "AsyncDeviceTags" = lazy_resource("siteline.network._resources.reference:AsyncDeviceTags")
    clients: "AsyncClients" = lazy_resource("siteline.network._resources.clients:AsyncClients")
    networks: "AsyncNetworks" = lazy_resource("siteline.network._resources.networks:AsyncNetworks")
    wans: "AsyncWans" = lazy_resource("siteline.network._resources.reference:AsyncWans")
    wifi: "AsyncWifi" = lazy_resource("siteline.network._resources.wifi:AsyncWifi")
    guests: "AsyncGuests" = lazy_resource("siteline.network._resources.hotspot:AsyncGuests")
    vouchers: "AsyncVouchers" = lazy_resource("siteline.network._resources.hotspot:AsyncVouchers")
    firewall_zones: "AsyncFirewallZones" = lazy_resource("siteline.network._resources.firewall:AsyncFirewallZones")
    firewall_policies: "AsyncFirewallPolicies" = lazy_resource(
        "siteline.network._resources.firewall:AsyncFirewallPolicies"
    )
    acl_rules: "AsyncAclRules" = lazy_resource("siteline.network._resources.acl:AsyncAclRules")
    dns_policies: "AsyncDnsPolicies" = lazy_resource("siteline.network._resources.dns:AsyncDnsPolicies")
    traffic_lists: "AsyncTrafficLists" = lazy_resource("siteline.network._resources.traffic_lists:AsyncTrafficLists")
    lags: "AsyncLags" = lazy_resource("siteline.network._resources.switching:AsyncLags")
    mc_lag_domains: "AsyncMcLagDomains" = lazy_resource("siteline.network._resources.switching:AsyncMcLagDomains")
    switch_stacks: "AsyncSwitchStacks" = lazy_resource("siteline.network._resources.switching:AsyncSwitchStacks")
    vpn_servers: "AsyncVpnServers" = lazy_resource("siteline.network._resources.vpn:AsyncVpnServers")
    vpn_tunnels: "AsyncVpnTunnels" = lazy_resource("siteline.network._resources.vpn:AsyncVpnTunnels")
    radius_profiles: "AsyncRadiusProfiles" = lazy_resource("siteline.network._resources.reference:AsyncRadiusProfiles")
    countries: "AsyncCountries" = lazy_resource("siteline.network._resources.reference:AsyncCountries")
    dpi: "AsyncDpi" = lazy_resource("siteline.network._resources.reference:AsyncDpi")

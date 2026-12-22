"""SD-WAN configurations, and how they're doing."""

from typing import Annotated, Any, Literal

from pydantic import BeforeValidator, Field

from siteline._model_base import ApiModel
from siteline.site_manager.models._common import Text


def _empty_if_none(value: object) -> object:
    return [] if value is None else value


class SdWanConfigOverview(ApiModel):
    """An SD-WAN configuration, as the list shows it."""

    id: str
    name: Text = None
    type: Annotated[Text, Field(description="Such as `sdwan-hbsp` (hub and spoke).")] = None


class SdWanNode(ApiModel):
    """A hub or spoke of an SD-WAN configuration: a site on a console."""

    id: str
    host_id: Annotated[str, Field(alias="hostId")]
    site_id: Annotated[str, Field(alias="siteId")]
    network_ids: Annotated[list[str], Field(alias="networkIds", description="The site's networks it shares.")] = []
    routes: Annotated[list[str], Field(description="Extra routes it advertises, as CIDR subnets.")] = []
    primary_wan: Annotated[Text, Field(alias="primaryWan", description="The WAN it uses, such as `WAN`.")] = None
    wan_failover: Annotated[bool, Field(alias="wanFailover")] = False
    hubs_priority: Annotated[
        list[str] | None,
        Field(
            alias="hubsPriority",
            description="A spoke's hubs, by ID, first preferred: only with custom routing to several hubs.",
        ),
    ] = None


class SdWanConfig(ApiModel):
    """An SD-WAN configuration: its hubs, spokes and settings."""

    id: str
    name: Text = None
    type: Annotated[Text, Field(description="Such as `sdwan-hbsp` (hub and spoke).")] = None
    variant: Annotated[Text, Field(description="Such as `single` (one hub).")] = None
    settings: Annotated[dict[str, Any], Field(description="The topology's settings, as the API names them.")] = {}
    hubs: list[SdWanNode] = []
    spokes: list[SdWanNode] = []


class SdWanWanStatus(ApiModel):
    """A WAN of a hub or spoke."""

    wan_id: Annotated[Text, Field(alias="wanId", description="Such as `WAN`; none for an unused one.")] = None
    ip: Text = None
    latency: Annotated[int | None, Field(description="In milliseconds.")] = None
    internet_issues: Annotated[
        list[dict[str, Any]],
        BeforeValidator(_empty_if_none),
        Field(alias="internetIssues", description="Problems with its internet connection; empty when there are none."),
    ] = []


class SdWanTunnel(ApiModel):
    """A tunnel between a spoke's WAN and a hub's."""

    spoke_wan_id: Annotated[Text, Field(alias="spokeWanId")] = None
    hub_wan_id: Annotated[Text, Field(alias="hubWanId")] = None
    status: Annotated[Text, Field(description="Such as `connected`.")] = None


class SdWanConnection(ApiModel):
    """A spoke's tunnels to one hub."""

    hub_id: Annotated[str, Field(alias="hubId")]
    tunnels: list[SdWanTunnel] = []


class SdWanNetworkStatus(ApiModel):
    """A network a hub shares, and its problems."""

    network_id: Annotated[str, Field(alias="networkId")]
    name: Text = None
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []


class SdWanRouteStatus(ApiModel):
    """A route a hub or spoke advertises, and its problems."""

    route_value: Annotated[str, Field(alias="routeValue", description="A CIDR subnet, such as `10.0.0.0/24`.")]
    errors: list[dict[str, Any]] = []
    warnings: list[dict[str, Any]] = []


class SdWanNodeStatus(ApiModel):
    """How a hub or spoke is doing."""

    id: str
    host_id: Annotated[str, Field(alias="hostId")]
    site_id: Annotated[str, Field(alias="siteId")]
    name: Text = None
    primary_wan_status: Annotated[SdWanWanStatus | None, Field(alias="primaryWanStatus")] = None
    secondary_wan_status: Annotated[SdWanWanStatus | None, Field(alias="secondaryWanStatus")] = None
    errors: list[Any] = []
    warnings: list[Any] = []
    apply_status: Annotated[
        Text, Field(alias="applyStatus", description="Whether its settings were applied: `OK`.")
    ] = None
    networks: Annotated[
        list[SdWanNetworkStatus], Field(description="The networks it shares, each with its problems.")
    ] = []
    routes: Annotated[
        list[SdWanRouteStatus], Field(description="The routes it advertises, each with its problems.")
    ] = []
    connections: Annotated[list[SdWanConnection], Field(description="A spoke's tunnels, per hub.")] = []


class SdWanStatus(ApiModel):
    """How an SD-WAN configuration is doing, per hub and spoke."""

    fingerprint: Annotated[Text, Field(description="Changes whenever the configuration does.")] = None
    updated_at: Annotated[int | None, Field(alias="updatedAt", description="Milliseconds since 1970, UTC.")] = None
    hubs: list[SdWanNodeStatus] = []
    spokes: list[SdWanNodeStatus] = []
    generate_status: Annotated[
        Literal["OK", "GENERATING", "GENERATE_FAILED"] | str | None,
        Field(alias="generateStatus", description="Whether the configuration was built for its consoles."),
    ] = None
    last_generated_at: Annotated[
        int | None, Field(alias="lastGeneratedAt", description="When it was last built: milliseconds since 1970, UTC.")
    ] = None
    errors: Annotated[list[dict[str, Any]], Field(description="Problems with the whole configuration.")] = []
    warnings: list[dict[str, Any]] = []

"""Internet metrics: each site's WAN, over time."""

from datetime import datetime
from typing import Annotated, Literal

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.site_manager.models._common import Text

type Interval = Literal["5m", "1h"]
"""How long each period of ISP metrics is: 5 minutes or 1 hour."""


class WanMetrics(ApiModel):
    """A WAN's internet connection over one period."""

    avg_latency: Annotated[int | None, Field(alias="avgLatency", description="Average latency, in milliseconds.")] = (
        None
    )
    max_latency: Annotated[int | None, Field(alias="maxLatency", description="Highest latency, in milliseconds.")] = (
        None
    )
    download_kbps: Annotated[int | None, Field(description="Download speed, in kilobits per second.")] = None
    upload_kbps: Annotated[int | None, Field(description="Upload speed, in kilobits per second.")] = None
    packet_loss: Annotated[float | None, Field(alias="packetLoss", description="Lost packets, in percent.")] = None
    uptime: Annotated[float | None, Field(description="Time online, in percent.")] = None
    downtime: Annotated[float | None, Field(description="Time offline, in seconds.")] = None
    isp_asn: Annotated[Text, Field(alias="ispAsn", description="The provider's autonomous system number.")] = None
    isp_name: Annotated[Text, Field(alias="ispName")] = None


class IspPeriodData(ApiModel):
    """A period's measurements."""

    wan: WanMetrics | None = None


class IspPeriod(ApiModel):
    """One 5-minute or 1-hour period."""

    metric_time: Annotated[datetime, Field(alias="metricTime", description="When the period starts, in UTC.")]
    version: Text = None
    data: IspPeriodData | None = None


class IspMetrics(ApiModel):
    """A site's internet connection over time."""

    metric_type: Annotated[Interval | str, Field(alias="metricType", description="Each period's length.")]
    host_id: Annotated[str, Field(alias="hostId")]
    site_id: Annotated[str, Field(alias="siteId")]
    periods: list[IspPeriod] = []


class IspSpeed(ApiModel):
    """A speed over a time range, in kilobits per second."""

    lowest: int
    latest: int
    highest: int


class IspProblem(ApiModel):
    """A period with time offline or lost packets."""

    metric_time: Annotated[datetime, Field(description="When the period starts, in UTC.")]
    downtime: Annotated[float | None, Field(description="Time offline, in seconds.")] = None
    uptime: Annotated[float | None, Field(description="Time online, in percent.")] = None
    packet_loss: Annotated[float | None, Field(description="Lost packets, in percent.")] = None
    max_latency: Annotated[int | None, Field(description="Highest latency, in milliseconds.")] = None


class IspSummary(ApiModel):
    """How a site's internet connection did over a time range."""

    host_id: str
    site_id: str
    interval: Annotated[Interval, Field(description="Each period's length.")]
    begin: Annotated[datetime | None, Field(description="When the first period starts, in UTC.")] = None
    end: Annotated[datetime | None, Field(description="When the last period starts, in UTC.")] = None
    periods: Annotated[int, Field(description="How many periods have measurements.")]
    missing_periods: Annotated[
        int,
        Field(
            description="How many between `begin` and `end` have none: the console may have been offline, so an "
            "outage could be missing from `downtime` and `problems`."
        ),
    ]
    isp_names: Annotated[
        list[str], Field(description="The providers seen, in order: more than one may mean a failover.")
    ] = []
    avg_latency: Annotated[float | None, Field(description="Average latency, in milliseconds.")] = None
    max_latency: Annotated[int | None, Field(description="Highest latency, in milliseconds.")] = None
    download_kbps: IspSpeed | None = None
    upload_kbps: IspSpeed | None = None
    downtime: Annotated[float, Field(description="Total time offline, in seconds.")]
    problem_count: Annotated[int, Field(description="How many periods had time offline or lost packets.")]
    problems: Annotated[
        list[IspProblem], Field(description="Those periods, oldest first: only the 20 worst if there are more.")
    ] = []


class IspQueryAnswer(ApiModel):
    """The answer to an ISP metrics query."""

    metrics: list[IspMetrics] = []
    status: Annotated[
        Text, Field(description="`partialSuccess` when some sites were left out: see `message`; none otherwise.")
    ] = None
    message: Annotated[Text, Field(description="Why sites were left out: not reachable by the key, or repeated.")] = (
        None
    )


class IspQuerySite(ApiModel):
    """A site to fetch ISP metrics for, and when."""

    host_id: Annotated[str, Field(alias="hostId", description="The console the site is on, from `hosts` or `sites`.")]
    site_id: Annotated[str, Field(alias="siteId", description="The site's ID, from `sites`.")]
    begin_timestamp: Annotated[datetime | None, Field(alias="beginTimestamp", description="The earliest, in UTC.")] = (
        None
    )
    end_timestamp: Annotated[datetime | None, Field(alias="endTimestamp", description="The latest, in UTC.")] = None


class IspQuery(ApiModel):
    """The sites, and times, an ISP metrics query asks for."""

    sites: list[IspQuerySite]

"""The sites' internet connections over time, under `/isp-metrics`."""

from collections.abc import Iterable
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

from clientx import AsyncResource, Json, Query, Resource, method
from clientx.tools import tool
from pydantic import Field

from siteline._constants import READS
from siteline.site_manager._resources._common import data
from siteline.site_manager.models import (
    Interval,
    IspMetrics,
    IspProblem,
    IspQuery,
    IspQueryAnswer,
    IspSpeed,
    IspSummary,
    WanMetrics,
)

type Duration = Annotated[Literal["24h", "7d", "30d"] | None, Query()]
type Begin = Annotated[datetime | None, Query(alias="beginTimestamp")]
type End = Annotated[datetime | None, Query(alias="endTimestamp")]

_DAY = timedelta(days=1)
_SHORTEST, _LONGEST = timedelta(hours=1), timedelta(days=30)
# The limits here tell a model what's wrong; `_range` checks a direct call.
type Lookback = Annotated[timedelta, Field(ge=_SHORTEST, le=_LONGEST)]
_LENGTHS: dict[Interval, timedelta] = {"5m": timedelta(minutes=5), "1h": timedelta(hours=1)}
# How many of the worst periods a summary lists, to stay short on a bad line.
_MOST_PROBLEMS = 20


def _range(duration: timedelta) -> tuple[Interval, datetime]:
    """Return the finest interval kept for `duration`, and when it begins.

    The API's own `duration` takes only 24 hours, 7 days or 30 days, so a
    summary sends when to begin instead.

    Raises:
        ValueError: If `duration` isn't from 1 hour to 30 days.
    """
    if not _SHORTEST <= duration <= _LONGEST:
        raise ValueError(f"duration must be from 1 hour to 30 days, not {duration}.")
    return "5m" if duration <= _DAY else "1h", datetime.now(UTC) - duration


def _speed(values: Iterable[int | None]) -> IspSpeed | None:
    known = [value for value in values if value is not None]
    return IspSpeed(lowest=min(known), latest=known[-1], highest=max(known)) if known else None


def _problem(time: datetime, wan: WanMetrics) -> IspProblem | None:
    if not wan.downtime and not wan.packet_loss and (wan.uptime is None or wan.uptime >= 100):
        return None
    return IspProblem(
        metric_time=time,
        downtime=wan.downtime,
        uptime=wan.uptime,
        packet_loss=wan.packet_loss,
        max_latency=wan.max_latency,
    )


def _severity(problem: IspProblem) -> tuple[float, float, float]:
    uptime = 100 if problem.uptime is None else problem.uptime
    return problem.downtime or 0, 100 - uptime, problem.packet_loss or 0


def _summarize(site: IspMetrics, interval: Interval) -> IspSummary:
    """Sum up a site's periods.

    A console that's offline may send no period at all, so the gaps between
    the first and last are counted too.
    """
    times = sorted({period.metric_time for period in site.periods})
    expected = round((times[-1] - times[0]) / _LENGTHS[interval]) + 1 if times else 0
    measured = {period.metric_time: period.data.wan for period in site.periods if period.data and period.data.wan}
    wans = [measured[time] for time in times if time in measured]
    averages = [wan.avg_latency for wan in wans if wan.avg_latency is not None]
    problems = [problem for time in times if time in measured and (problem := _problem(time, measured[time]))]
    worst = sorted(problems, key=_severity, reverse=True)[:_MOST_PROBLEMS]
    return IspSummary(
        host_id=site.host_id,
        site_id=site.site_id,
        interval=interval,
        begin=times[0] if times else None,
        end=times[-1] if times else None,
        periods=len(wans),
        missing_periods=max(expected - len(wans), 0),
        isp_names=list(dict.fromkeys(wan.isp_name for wan in wans if wan.isp_name)),
        avg_latency=round(sum(averages) / len(averages), 1) if averages else None,
        max_latency=max((wan.max_latency for wan in wans if wan.max_latency is not None), default=None),
        download_kbps=_speed(wan.download_kbps for wan in wans),
        upload_kbps=_speed(wan.upload_kbps for wan in wans),
        downtime=sum(wan.downtime or 0 for wan in wans),
        problem_count=len(problems),
        problems=sorted(worst, key=lambda problem: problem.metric_time),
    )


class IspMetricsResource(Resource, prefix="/isp-metrics", tags=["isp_metrics"]):
    """Each site's internet connection: latency, speed, loss and uptime."""

    @method.get("/{interval}", decoder=data(list[IspMetrics]))
    def get(
        self, interval: Interval, *, duration: Duration = None, begin: Begin = None, end: End = None
    ) -> list[IspMetrics]:
        """Fetch every site's internet metrics over a time range.

        One `IspMetrics` per site, each with a period every 5 minutes or every
        hour: latency, download and upload speed, packet loss and uptime of
        its WAN. Give a range: without one the API sends days of periods
        (about 2,600 at `5m`). To sum up a range, use `isp_metrics_summary`.
        For chosen sites only, use `isp_metrics_query`.

        Args:
            interval: Each period's length: `5m` (kept 24 hours) or `1h`
                (kept 30 days).
            duration: How far back from now: `24h` with `5m`, `7d` or `30d`
                with `1h`. Not with `begin` or `end`.
            begin: The earliest period, in UTC.
            end: The latest period, in UTC.
        """
        ...

    @method.post("/{interval}/query", decoder=data(IspQueryAnswer), tool_options=READS)
    def query(self, interval: Interval, query: Annotated[IspQuery, Json()]) -> IspQueryAnswer:
        """Fetch the internet metrics of chosen sites, each over its own range.

        A POST that only reads: it changes nothing. Use it for a few sites, by
        their `host_id` and `site_id` from `sites_list`; for every site, use
        `isp_metrics_get`.

        Args:
            interval: Each period's length: `5m` (kept 24 hours) or `1h`
                (kept 30 days).
            query: The sites, each with an optional `begin_timestamp` and
                `end_timestamp` in UTC.
        """
        ...

    @tool(read_only=True, idempotent=True)
    def summary(self, duration: Lookback = _DAY) -> list[IspSummary]:
        """Sum up how every site's internet has been: speed, latency, outages.

        The one to use for a general question, such as how the internet was
        this week. It reads the same periods as `isp_metrics_get`, every 5
        minutes for up to 24 hours and every hour for longer, and returns
        totals, with only the periods that had time offline or lost packets.
        For the others, use `isp_metrics_get`.

        Args:
            duration: How far back from now, 1 hour to 30 days, as an ISO 8601
                duration: `PT6H` is 6 hours, `P7D` 7 days. 24 hours if left
                out.
        """
        interval, begin = _range(duration)
        return [_summarize(site, interval) for site in self.get(interval, begin=begin)]


class AsyncIspMetricsResource(AsyncResource, prefix="/isp-metrics", tags=["isp_metrics"]):
    """Each site's internet connection: latency, speed, loss and uptime."""

    @method.get("/{interval}", decoder=data(list[IspMetrics]))
    async def get(
        self, interval: Interval, *, duration: Duration = None, begin: Begin = None, end: End = None
    ) -> list[IspMetrics]:
        """Fetch every site's internet metrics over a time range.

        One `IspMetrics` per site, each with a period every 5 minutes or every
        hour: latency, download and upload speed, packet loss and uptime of
        its WAN. Give a range: without one the API sends days of periods
        (about 2,600 at `5m`). To sum up a range, use `isp_metrics_summary`.
        For chosen sites only, use `isp_metrics_query`.

        Args:
            interval: Each period's length: `5m` (kept 24 hours) or `1h`
                (kept 30 days).
            duration: How far back from now: `24h` with `5m`, `7d` or `30d`
                with `1h`. Not with `begin` or `end`.
            begin: The earliest period, in UTC.
            end: The latest period, in UTC.
        """
        ...

    @method.post("/{interval}/query", decoder=data(IspQueryAnswer), tool_options=READS)
    async def query(self, interval: Interval, query: Annotated[IspQuery, Json()]) -> IspQueryAnswer:
        """Fetch the internet metrics of chosen sites, each over its own range.

        A POST that only reads: it changes nothing. Use it for a few sites, by
        their `host_id` and `site_id` from `sites_list`; for every site, use
        `isp_metrics_get`.

        Args:
            interval: Each period's length: `5m` (kept 24 hours) or `1h`
                (kept 30 days).
            query: The sites, each with an optional `begin_timestamp` and
                `end_timestamp` in UTC.
        """
        ...

    @tool(read_only=True, idempotent=True)
    async def summary(self, duration: Lookback = _DAY) -> list[IspSummary]:
        """Sum up how every site's internet has been: speed, latency, outages.

        The one to use for a general question, such as how the internet was
        this week. It reads the same periods as `isp_metrics_get`, every 5
        minutes for up to 24 hours and every hour for longer, and returns
        totals, with only the periods that had time offline or lost packets.
        For the others, use `isp_metrics_get`.

        Args:
            duration: How far back from now, 1 hour to 30 days, as an ISO 8601
                duration: `PT6H` is 6 hours, `P7D` 7 days. 24 hours if left
                out.
        """
        interval, begin = _range(duration)
        return [_summarize(site, interval) for site in await self.get(interval, begin=begin)]

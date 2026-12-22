import datetime as dt
from uuid import UUID

import pytest

from siteline.network.filters import Filter, all_of, any_of, field, like_escape, literal


@pytest.mark.parametrize(
    ("built", "expected"),
    [
        # The examples in UniFi's filtering docs.
        (field("id").eq(123), "id.eq(123)"),
        (field("name").is_not_null(), "name.isNotNull()"),
        (
            field("createdAt").in_(dt.date(2025, 1, 1), dt.date(2025, 1, 5)),
            "createdAt.in(2025-01-01, 2025-01-05)",
        ),
        (
            field("name").is_null() & field("createdAt").gt(dt.date(2025, 1, 1)),
            "and(name.isNull(), createdAt.gt(2025-01-01))",
        ),
        (~field("name").like("guest*"), "not(name.like('guest*'))"),
        (field("name").eq("Hello, 'World'!"), "name.eq('Hello, ''World''!')"),
        (
            field("connectedAt").ge(dt.datetime(2025, 1, 29, 13, 39, 11, tzinfo=dt.timezone(dt.timedelta(hours=1)))),
            "connectedAt.ge(2025-01-29T12:39:11Z)",
        ),
        # `in` and `notIn` take their values flat: brackets are a parse error.
        (field("state").in_("ONLINE", "OFFLINE"), "state.in('ONLINE', 'OFFLINE')"),
        (field("state").not_in("ONLINE"), "state.notIn('ONLINE')"),
        (field("enabled").eq(True), "enabled.eq(true)"),
        (field("enabled").ne(False), "enabled.ne(false)"),
        (field("ttlSeconds").le(3.5), "ttlSeconds.le(3.5)"),
        (field("id").eq(UUID(int=1)), "id.eq(00000000-0000-0000-0000-000000000001)"),
        (field("x").lt(1) | field("x").ge(9), "or(x.lt(1), x.ge(9))"),
        (field("tags").is_empty(), "tags.isEmpty()"),
        (field("features").contains("switching"), "features.contains('switching')"),
        (field("f").contains_any("a", "b"), "f.containsAny('a', 'b')"),
        (field("f").contains_all("a", "b"), "f.containsAll('a', 'b')"),
        (field("f").contains_exactly("a"), "f.containsExactly('a')"),
        (all_of(field("a").eq(1)), "a.eq(1)"),
        (any_of("a.eq(1)", "b.eq(2)", "c.eq(3)"), "or(a.eq(1), b.eq(2), c.eq(3))"),
        (field("name").like(like_escape("v1.2*") + "*"), r"name.like('v1\.2\**')"),
    ],
)
def test_filters(built: Filter, expected: str) -> None:
    assert built == expected
    assert isinstance(built, str)


def test_a_naive_datetime_is_refused() -> None:
    with pytest.raises(ValueError, match="timezone"):
        literal(dt.datetime(2025, 1, 1))  # noqa: DTZ001

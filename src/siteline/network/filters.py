"""Build UniFi filter expressions, with the quoting right.

Every list endpoint takes `filter` as a string, in UniFi's syntax:
`<property>.<function>(<values>)`, combined with `and(...)`, `or(...)` and
`not(...)`. Write one by hand, or build it here: a `Filter` is a `str`, so it
goes wherever a filter does.

Example:
    from siteline.network.filters import field

    online = field("state").eq("ONLINE")
    aps = online & field("features").contains("accessPoint")
    # aps == "and(state.eq('ONLINE'), features.contains('accessPoint'))"
    api.devices.list(site_id, filter=aps)

Values are written by their Python type: a `str` in single quotes (a quote
inside doubled), `bool` as `true` or `false`, numbers as they are, a `UUID`
bare, a `date` as `2026-12-31`, and a `datetime`, which needs a timezone, in
UTC as `2026-12-31T23:59:00Z`. Property names are the API's, in camelCase,
with dots for nested ones: `metadata.origin`. Each list's docstring names the
properties it filters on.
"""

import datetime as dt
from uuid import UUID

__all__ = ["Filter", "Property", "Value", "all_of", "any_of", "field", "like_escape", "literal"]

type Value = str | int | float | bool | dt.date | dt.datetime | UUID


def literal(value: Value) -> str:
    """Write one value as UniFi's filter syntax does.

    Raises:
        ValueError: For a `datetime` without a timezone, whose moment is
            unknown.
    """
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int | float):
        return repr(value)
    if isinstance(value, UUID):
        return str(value)
    if isinstance(value, dt.datetime):
        if value.tzinfo is None:
            raise ValueError(f"A datetime in a filter needs a timezone: {value!r}.")
        return value.astimezone(dt.UTC).isoformat().replace("+00:00", "Z")
    if isinstance(value, dt.date):
        return value.isoformat()
    return "'" + value.replace("'", "''") + "'"


class Filter(str):
    """A filter expression: a `str`, which `&`, `|` and `~` combine.

    `a & b` is `and(a, b)`, `a | b` is `or(a, b)`, and `~a` is `not(a)`.
    """

    __slots__ = ()

    def __and__(self, other: str) -> "Filter":
        return all_of(self, other)

    def __or__(self, other: str) -> "Filter":
        return any_of(self, other)

    def __invert__(self) -> "Filter":
        return Filter(f"not({self})")


class Property(str):
    """A property to filter on, such as `name` or `metadata.origin`."""

    __slots__ = ()

    def _call(self, function: str, *values: Value) -> Filter:
        return Filter(f"{self}.{function}({', '.join(literal(value) for value in values)})")

    def is_null(self) -> Filter:
        """Match items without this property."""
        return self._call("isNull")

    def is_not_null(self) -> Filter:
        """Match items with this property."""
        return self._call("isNotNull")

    def eq(self, value: Value) -> Filter:
        """Match items whose property equals `value`."""
        return self._call("eq", value)

    def ne(self, value: Value) -> Filter:
        """Match items whose property doesn't equal `value`."""
        return self._call("ne", value)

    def gt(self, value: Value) -> Filter:
        """Match items whose property is greater than `value`."""
        return self._call("gt", value)

    def ge(self, value: Value) -> Filter:
        """Match items whose property is `value` or greater."""
        return self._call("ge", value)

    def lt(self, value: Value) -> Filter:
        """Match items whose property is less than `value`."""
        return self._call("lt", value)

    def le(self, value: Value) -> Filter:
        """Match items whose property is `value` or less."""
        return self._call("le", value)

    def like(self, pattern: str) -> Filter:
        """Match a string property against a pattern.

        In `pattern`, `*` matches any text and `.` any one character; to
        match them as they are, pass the text through `like_escape` first:
        `like(like_escape("v1.2") + "*")`.
        """
        return self._call("like", pattern)

    def in_(self, value: Value, *values: Value) -> Filter:
        """Match items whose property is one of the values."""
        return self._call("in", value, *values)

    def not_in(self, value: Value, *values: Value) -> Filter:
        """Match items whose property is none of the values."""
        return self._call("notIn", value, *values)

    def is_empty(self) -> Filter:
        """Match items whose set property is empty."""
        return self._call("isEmpty")

    def contains(self, value: Value) -> Filter:
        """Match items whose set property contains `value`."""
        return self._call("contains", value)

    def contains_any(self, value: Value, *values: Value) -> Filter:
        """Match items whose set property contains any of the values."""
        return self._call("containsAny", value, *values)

    def contains_all(self, value: Value, *values: Value) -> Filter:
        """Match items whose set property contains all of the values."""
        return self._call("containsAll", value, *values)

    def contains_exactly(self, value: Value, *values: Value) -> Filter:
        """Match items whose set property holds exactly these values."""
        return self._call("containsExactly", value, *values)


def field(name: str) -> Property:
    """Return a property to filter on, by its API name, such as `macAddress`."""
    return Property(name)


def all_of(first: str, *others: str) -> Filter:
    """Match items that match every filter: `and(...)`."""
    return Filter(f"and({', '.join((first, *others))})") if others else Filter(first)


def any_of(first: str, *others: str) -> Filter:
    """Match items that match any of the filters: `or(...)`."""
    return Filter(f"or({', '.join((first, *others))})") if others else Filter(first)


def like_escape(text: str) -> str:
    r"""Escape `.`, `*` and `\` so `like` matches them as they are."""
    return text.replace("\\", "\\\\").replace(".", "\\.").replace("*", "\\*")

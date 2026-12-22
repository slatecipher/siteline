"""What Site Manager's resources share: the envelope and paging."""

from collections.abc import Callable
from typing import Annotated

from clientx import Query, Response
from clientx.paging import Cursor
from pydantic import TypeAdapter

# Every list takes these. `pageSize` is a string in the spec, but a number.
type PageSize = Annotated[int | None, Query(alias="pageSize", ge=1)]
type NextToken = Annotated[str | None, Query(alias="nextToken")]

# A list's items are in `data`; the last page has no `nextToken` at all.
TOKENS = Cursor(param="nextToken", next="nextToken", items="data")


def data[T](kind: type[T]) -> Callable[[Response], T]:
    """Return a decoder that validates the envelope's `data` as `kind`.

    Every answer is `{"data": ..., "httpStatusCode": ..., "traceId": ...}`:
    the endpoints return what's in `data`.
    """
    adapter: TypeAdapter[T] = TypeAdapter(kind)

    def decode(response: Response) -> T:
        return adapter.validate_python(response.json()["data"])

    return decode

"""What the resources share: list parameters and dump options."""

from typing import Annotated

from clientx import DumpOptions, Query

from siteline._model_base import REVEAL_SECRETS

# A list's paging and filter, as every list endpoint takes them.
type Offset = Annotated[int | None, Query(ge=0)]
type Limit = Annotated[int | None, Query(ge=0, le=200)]
type VoucherLimit = Annotated[int | None, Query(ge=0, le=1000)]
type PageSize = Annotated[int, Query(ge=1, le=200)]
type VoucherPageSize = Annotated[int, Query(ge=1, le=1000)]
type Filter = Annotated[str | None, Query()]

# A body built from a model: only the fields set, passwords and passphrases
# as they are rather than masked.
SEND_SET: DumpOptions = {"exclude_unset": True, "context": {REVEAL_SECRETS: True}}
# A body built from keyword arguments: those not given are left out.
SEND_GIVEN: DumpOptions = {"exclude_none": True}

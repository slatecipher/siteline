"""Types every area's models share."""

from datetime import datetime
from typing import Annotated

from pydantic import BeforeValidator

from siteline._model_base import Redacted


def _none_if_empty(value: object) -> object:
    return None if value == "" else value


# A string or time the API sends as "" for none.
type Text = Annotated[str | None, BeforeValidator(_none_if_empty)]
type Time = Annotated[datetime | None, BeforeValidator(_none_if_empty)]
# Text that's personal or sensitive: see `Redacted`.
type RedactedText = Annotated[Redacted[str] | None, BeforeValidator(_none_if_empty)]

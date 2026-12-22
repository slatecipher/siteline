# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `users` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Field

from siteline._model_base import ApiModel, Redacted

__all__ = [
    "IdentityUser",
    "User",
]


class IdentityUser(ApiModel):
    """Identity user"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["ulpUser"], Field(alias="modelKey", description="The model key of the ulpUser")] = (
        "ulpUser"
    )
    email: Annotated[
        Redacted[str], Field(description="Email of ulp user, empty string when none is set in UniFi Identity")
    ]
    first_name: Annotated[Redacted[str], Field(alias="firstName", description="The first name of ulp user")]
    full_name: Annotated[Redacted[str], Field(alias="fullName", description="Fullname of ulp user")]
    id: Annotated[str, Field(description="The primary key of ulpUser")]
    last_name: Annotated[Redacted[str], Field(alias="lastName", description="The last name of ulp user")]
    status: Annotated[Literal["ACTIVE", "DEACTIVATED"] | str, Field(description="Active status of ulp user")]


class User(ApiModel):
    """User"""

    _tags: ClassVar[tuple[str, ...]] = ("model_key",)

    model_key: Annotated[Literal["user"], Field(alias="modelKey", description="The model key of the user")] = "user"
    email: Annotated[Redacted[str] | None, Field(description="The user email.")]
    first_name: Annotated[Redacted[str] | None, Field(alias="firstName", description="The user first-name.")]
    id: Annotated[str, Field(description="The primary key of user")]
    last_name: Annotated[Redacted[str] | None, Field(alias="lastName", description="The user last-name.")]
    name: Annotated[Redacted[str], Field(description="The user name (first-name + last-name).")]
    ucore_user_id: Annotated[
        str | None,
        Field(
            alias="ucoreUserId",
            description="The unique id of the UniFi Identity user. Matches the id field of the corresponding UlpUser.",
        ),
    ]

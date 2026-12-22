"""What an API key is, and which parts of Ubiquiti's cloud it reaches."""

from typing import Annotated, Literal

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.site_manager.models._common import Time

type Surface = Literal["site-manager", "connector", "mobility", "carrier"] | str
"""A part of Ubiquiti's cloud an API key may reach."""


class KeyInfo(ApiModel):
    """The API key itself."""

    id: Annotated[str, Field(description="The key's ID.")]
    type: Annotated[str, Field(description="Its kind, such as `SITE_MANAGER`.")]
    expires_at: Annotated[Time, Field(alias="expiresAt", description="When it stops working, in UTC.")] = None


class HostScope(ApiModel):
    """Which consoles a grant covers."""

    wildcard: Annotated[bool, Field(description="Whether it covers every console, now and later.")]
    count: Annotated[int, Field(description="How many it names, when it isn't a wildcard.")]


class KeyGrant(ApiModel):
    """What the key was granted on one surface, as chosen when it was made."""

    surface: Annotated[Surface, Field(description="The part of the cloud: `site-manager` or `connector`.")]
    access: Annotated[str, Field(description="`read` for read-only, or a wider access level.")]
    apps: Annotated[
        list[str] | None,
        Field(description="For `connector`: the console apps it reaches, such as `network` and `protect`."),
    ] = None
    hosts: Annotated[HostScope | None, Field(description="For `connector`: the consoles it reaches.")] = None


class SurfaceReach(ApiModel):
    """Whether the key can use one surface, and why, in Ubiquiti's words."""

    surface: Annotated[Surface, Field(description="The part of the cloud, such as `site-manager` or `mobility`.")]
    allowed: Annotated[bool, Field(description="Whether the key can call it at all.")]
    reason: Annotated[str, Field(description="Why, such as which methods a read-only grant admits.")]
    writes: Annotated[bool | None, Field(description="Whether it may change anything there.")] = None
    applications: Annotated[list[str] | None, Field(description="For `connector`: the console apps it reaches.")] = None


class KeyAccess(ApiModel):
    """What an API key is, and what it can reach."""

    key: KeyInfo
    grants: Annotated[list[KeyGrant], Field(alias="keyGrants", description="What the key was granted, per surface.")]
    reach: Annotated[
        list[SurfaceReach],
        Field(description="Every surface, allowed or not, with the reason: check here before calling one."),
    ]

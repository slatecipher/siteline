# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `switching` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import UserDefinedEntityMetadata

__all__ = [
    "LagDetails",
    "LagMember",
    "LocalLagGlobal",
    "McLagDomain",
    "McLagGlobal",
    "McLagLocal",
    "McLagPeer",
    "OtherLagDetails",
    "SwitchStack",
    "SwitchStackLagGlobal",
    "SwitchStackLagLocal",
    "SwitchStackLagMember",
    "SwitchStackUnit",
]


type LagDetails = Annotated[
    Annotated[LocalLagGlobal, Tag("LocalLagGlobal")]
    | Annotated[McLagGlobal, Tag("McLagGlobal")]
    | Annotated[SwitchStackLagGlobal, Tag("SwitchStackLagGlobal")]
    | Annotated[OtherLagDetails, Tag("OtherLagDetails")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {"LOCAL": "LocalLagGlobal", "MULTI_CHASSIS": "McLagGlobal", "SWITCH_STACK": "SwitchStackLagGlobal"},
            "OtherLagDetails",
        )
    ),
]
"""LAG details: one of its variants, by `type`; `OtherLagDetails` for one siteline doesn't know."""


class LagMember(ApiModel):
    """LAG member"""

    device_id: Annotated[UUID, Field(alias="deviceId")]
    port_idxs: Annotated[list[int], Field(alias="portIdxs")]


class LocalLagGlobal(ApiModel):
    """Local LAG global"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["LOCAL"] = "LOCAL"
    id: UUID
    members: list[LagMember]
    metadata: UserDefinedEntityMetadata


class McLagDomain(ApiModel):
    """MC LAG domain"""

    id: UUID
    lags: list[McLagLocal]
    metadata: UserDefinedEntityMetadata
    name: str
    peers: list[McLagPeer]


class McLagGlobal(ApiModel):
    """MC LAG global"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["MULTI_CHASSIS"] = "MULTI_CHASSIS"
    id: UUID
    mc_lag_domain_id: Annotated[UUID, Field(alias="mcLagDomainId")]
    members: list[LagMember]
    metadata: UserDefinedEntityMetadata


class McLagLocal(ApiModel):
    """MC LAG local"""

    id: UUID
    members: list[LagMember]
    metadata: UserDefinedEntityMetadata


class McLagPeer(ApiModel):
    """MC LAG peer"""

    device_id: Annotated[UUID, Field(alias="deviceId")]
    link_port_idxs: Annotated[list[int], Field(alias="linkPortIdxs")]
    role: Literal["TOP", "BOTTOM"] | str


class OtherLagDetails(ApiModel):
    """A variant of `LagDetails` siteline doesn't know yet: its common fields."""

    id: UUID
    metadata: UserDefinedEntityMetadata
    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["LOCAL", "MULTI_CHASSIS", "SWITCH_STACK"]}})]


class SwitchStack(ApiModel):
    """Switch stack"""

    device_id: Annotated[UUID | None, Field(alias="deviceId")] = None
    id: UUID
    lags: list[SwitchStackLagLocal]
    metadata: UserDefinedEntityMetadata
    name: str
    units: list[SwitchStackUnit]


class SwitchStackLagGlobal(ApiModel):
    """Switch stack LAG global"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SWITCH_STACK"] = "SWITCH_STACK"
    id: UUID
    members: list[SwitchStackLagMember]
    metadata: UserDefinedEntityMetadata
    switch_stack_id: Annotated[UUID, Field(alias="switchStackId")]


class SwitchStackLagLocal(ApiModel):
    """Switch stack LAG local"""

    id: UUID
    members: list[SwitchStackLagMember]
    metadata: UserDefinedEntityMetadata


class SwitchStackLagMember(ApiModel):
    """Switch stack LAG member"""

    port_idxs: Annotated[list[int], Field(alias="portIdxs")]
    unit_id: Annotated[int, Field(alias="unitId")]
    unit_mac_address: Annotated[str, Field(alias="unitMacAddress")]


class SwitchStackUnit(ApiModel):
    """Switch stack unit"""

    id: int
    mac_address: Annotated[str, Field(alias="macAddress")]
    order: int | None = None
    role: Literal["ACTIVE_CONTROLLER", "BACKUP_CONTROLLER", "MEMBER"] | str | None = None

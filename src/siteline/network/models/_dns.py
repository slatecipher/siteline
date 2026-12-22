# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Network API's models of the `dns` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal
from uuid import UUID

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of
from siteline.network.models._common import UserDefinedEntityMetadata

__all__ = [
    "DnsARecord",
    "DnsARecordCreateUpdate",
    "DnsAaaaRecord",
    "DnsAaaaRecordCreateUpdate",
    "DnsCnameRecord",
    "DnsCnameRecordCreateUpdate",
    "DnsForwardDomainPolicy",
    "DnsForwardDomainPolicyCreateUpdate",
    "DnsMxRecord",
    "DnsMxRecordCreateUpdate",
    "DnsPolicy",
    "DnsPolicyCreateUpdate",
    "DnsSrvRecord",
    "DnsSrvRecordCreateUpdate",
    "DnsTxtRecord",
    "DnsTxtRecordCreateUpdate",
    "OtherDnsPolicy",
    "OtherDnsPolicyCreateUpdate",
]


class DnsARecord(ApiModel):
    """DNS A record"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["A_RECORD"] = "A_RECORD"
    domain: str
    enabled: bool
    id: UUID
    ipv4_address: Annotated[str, Field(alias="ipv4Address")]
    metadata: UserDefinedEntityMetadata
    ttl_seconds: Annotated[int, Field(alias="ttlSeconds", description="Time to live in seconds.")]


class DnsARecordCreateUpdate(ApiModel):
    """DNS A record create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["A_RECORD"] = "A_RECORD"
    domain: str
    enabled: bool
    ipv4_address: Annotated[str, Field(alias="ipv4Address")]
    ttl_seconds: Annotated[int, Field(alias="ttlSeconds", description="Time to live in seconds.")]


class DnsAaaaRecord(ApiModel):
    """DNS AAAA record"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["AAAA_RECORD"] = "AAAA_RECORD"
    domain: str
    enabled: bool
    id: UUID
    ipv6_address: Annotated[str, Field(alias="ipv6Address")]
    metadata: UserDefinedEntityMetadata
    ttl_seconds: Annotated[int, Field(alias="ttlSeconds", description="Time to live in seconds.")]


class DnsAaaaRecordCreateUpdate(ApiModel):
    """DNS AAAA record create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["AAAA_RECORD"] = "AAAA_RECORD"
    domain: str
    enabled: bool
    ipv6_address: Annotated[str, Field(alias="ipv6Address")]
    ttl_seconds: Annotated[int, Field(alias="ttlSeconds", description="Time to live in seconds.")]


class DnsCnameRecord(ApiModel):
    """DNS CNAME record"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["CNAME_RECORD"] = "CNAME_RECORD"
    domain: str
    enabled: bool
    id: UUID
    metadata: UserDefinedEntityMetadata
    target_domain: Annotated[str, Field(alias="targetDomain")]
    ttl_seconds: Annotated[int, Field(alias="ttlSeconds", description="Time to live in seconds.")]


class DnsCnameRecordCreateUpdate(ApiModel):
    """DNS CNAME record create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["CNAME_RECORD"] = "CNAME_RECORD"
    domain: str
    enabled: bool
    target_domain: Annotated[str, Field(alias="targetDomain")]
    ttl_seconds: Annotated[int, Field(alias="ttlSeconds", description="Time to live in seconds.")]


class DnsForwardDomainPolicy(ApiModel):
    """DNS forward domain policy"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["FORWARD_DOMAIN"] = "FORWARD_DOMAIN"
    domain: str
    enabled: bool
    id: UUID
    ip_address: Annotated[
        str, Field(alias="ipAddress", description="IP address of the DNS Server that the DNS query is forwarded to.")
    ]
    metadata: UserDefinedEntityMetadata


class DnsForwardDomainPolicyCreateUpdate(ApiModel):
    """DNS forward domain policy create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["FORWARD_DOMAIN"] = "FORWARD_DOMAIN"
    domain: str
    enabled: bool
    ip_address: Annotated[
        str, Field(alias="ipAddress", description="IP address of the DNS Server that the DNS query is forwarded to.")
    ]


class DnsMxRecord(ApiModel):
    """DNS MX record"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["MX_RECORD"] = "MX_RECORD"
    domain: str
    enabled: bool
    id: UUID
    mail_server_domain: Annotated[str, Field(alias="mailServerDomain")]
    metadata: UserDefinedEntityMetadata
    priority: Annotated[int, Field(description="Priority. A lower number is preferred.")]


class DnsMxRecordCreateUpdate(ApiModel):
    """DNS MX record create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["MX_RECORD"] = "MX_RECORD"
    domain: str
    enabled: bool
    mail_server_domain: Annotated[str, Field(alias="mailServerDomain")]
    priority: Annotated[int, Field(description="Priority. A lower number is preferred.")]


type DnsPolicy = Annotated[
    Annotated[DnsAaaaRecord, Tag("DnsAaaaRecord")]
    | Annotated[DnsARecord, Tag("DnsARecord")]
    | Annotated[DnsCnameRecord, Tag("DnsCnameRecord")]
    | Annotated[DnsForwardDomainPolicy, Tag("DnsForwardDomainPolicy")]
    | Annotated[DnsMxRecord, Tag("DnsMxRecord")]
    | Annotated[DnsSrvRecord, Tag("DnsSrvRecord")]
    | Annotated[DnsTxtRecord, Tag("DnsTxtRecord")]
    | Annotated[OtherDnsPolicy, Tag("OtherDnsPolicy")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "AAAA_RECORD": "DnsAaaaRecord",
                "A_RECORD": "DnsARecord",
                "CNAME_RECORD": "DnsCnameRecord",
                "FORWARD_DOMAIN": "DnsForwardDomainPolicy",
                "MX_RECORD": "DnsMxRecord",
                "SRV_RECORD": "DnsSrvRecord",
                "TXT_RECORD": "DnsTxtRecord",
            },
            "OtherDnsPolicy",
        )
    ),
]
"""DNS policy: one of its variants, by `type`; `OtherDnsPolicy` for one siteline doesn't know."""


type DnsPolicyCreateUpdate = Annotated[
    Annotated[DnsAaaaRecordCreateUpdate, Tag("DnsAaaaRecordCreateUpdate")]
    | Annotated[DnsARecordCreateUpdate, Tag("DnsARecordCreateUpdate")]
    | Annotated[DnsCnameRecordCreateUpdate, Tag("DnsCnameRecordCreateUpdate")]
    | Annotated[DnsForwardDomainPolicyCreateUpdate, Tag("DnsForwardDomainPolicyCreateUpdate")]
    | Annotated[DnsMxRecordCreateUpdate, Tag("DnsMxRecordCreateUpdate")]
    | Annotated[DnsSrvRecordCreateUpdate, Tag("DnsSrvRecordCreateUpdate")]
    | Annotated[DnsTxtRecordCreateUpdate, Tag("DnsTxtRecordCreateUpdate")]
    | Annotated[OtherDnsPolicyCreateUpdate, Tag("OtherDnsPolicyCreateUpdate")],
    Discriminator(
        tag_of(
            "type",
            "type",
            {
                "AAAA_RECORD": "DnsAaaaRecordCreateUpdate",
                "A_RECORD": "DnsARecordCreateUpdate",
                "CNAME_RECORD": "DnsCnameRecordCreateUpdate",
                "FORWARD_DOMAIN": "DnsForwardDomainPolicyCreateUpdate",
                "MX_RECORD": "DnsMxRecordCreateUpdate",
                "SRV_RECORD": "DnsSrvRecordCreateUpdate",
                "TXT_RECORD": "DnsTxtRecordCreateUpdate",
            },
            "OtherDnsPolicyCreateUpdate",
        )
    ),
]
"""DNS policy create update: one of its variants, by `type`; `OtherDnsPolicyCreateUpdate` for one siteline doesn't know."""


class DnsSrvRecord(ApiModel):
    """DNS SRV record"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SRV_RECORD"] = "SRV_RECORD"
    domain: str
    enabled: bool
    id: UUID
    metadata: UserDefinedEntityMetadata
    port: int
    priority: Annotated[int, Field(description="Priority. A lower number is preferred.")]
    protocol: Annotated[str, Field(description="Protocol used by the service.")]
    server_domain: Annotated[
        str, Field(alias="serverDomain", description="Domain of the server that is running the service.")
    ]
    service: Annotated[str, Field(description="Service associated with this SRV record.")]
    weight: Annotated[
        int,
        Field(
            description="Weight. A relative value applicable for records with the same priority. A lower number is preferred."
        ),
    ]


class DnsSrvRecordCreateUpdate(ApiModel):
    """DNS SRV record create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["SRV_RECORD"] = "SRV_RECORD"
    domain: str
    enabled: bool
    port: int
    priority: Annotated[int, Field(description="Priority. A lower number is preferred.")]
    protocol: Annotated[str, Field(description="Protocol used by the service.")]
    server_domain: Annotated[
        str, Field(alias="serverDomain", description="Domain of the server that is running the service.")
    ]
    service: Annotated[str, Field(description="Service associated with this SRV record.")]
    weight: Annotated[
        int,
        Field(
            description="Weight. A relative value applicable for records with the same priority. A lower number is preferred."
        ),
    ]


class DnsTxtRecord(ApiModel):
    """DNS TXT record"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["TXT_RECORD"] = "TXT_RECORD"
    domain: str
    enabled: bool
    id: UUID
    metadata: UserDefinedEntityMetadata
    text: Annotated[
        str,
        Field(
            description='The text value associated with this TXT DNS record. Text can contain up to four 255-character strings. Lines containing commas must be enclosed in double quotes (").'
        ),
    ]


class DnsTxtRecordCreateUpdate(ApiModel):
    """DNS TXT record create update"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["TXT_RECORD"] = "TXT_RECORD"
    domain: str
    enabled: bool
    text: Annotated[
        str,
        Field(
            description='The text value associated with this TXT DNS record. Text can contain up to four 255-character strings. Lines containing commas must be enclosed in double quotes (").'
        ),
    ]


class OtherDnsPolicy(ApiModel):
    """A variant of `DnsPolicy` siteline doesn't know yet: its common fields."""

    domain: str | None = None
    enabled: bool
    id: UUID
    metadata: UserDefinedEntityMetadata
    type: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "AAAA_RECORD",
                        "A_RECORD",
                        "CNAME_RECORD",
                        "FORWARD_DOMAIN",
                        "MX_RECORD",
                        "SRV_RECORD",
                        "TXT_RECORD",
                    ]
                }
            }
        ),
    ]


class OtherDnsPolicyCreateUpdate(ApiModel):
    """A variant of `DnsPolicyCreateUpdate` siteline doesn't know yet: its common fields."""

    enabled: bool
    type: Annotated[
        str,
        Field(
            json_schema_extra={
                "not": {
                    "enum": [
                        "AAAA_RECORD",
                        "A_RECORD",
                        "CNAME_RECORD",
                        "FORWARD_DOMAIN",
                        "MX_RECORD",
                        "SRV_RECORD",
                        "TXT_RECORD",
                    ]
                }
            }
        ),
    ]

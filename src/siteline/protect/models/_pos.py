# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `pos` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, Literal

from pydantic import Field

from siteline._model_base import ApiModel

__all__ = [
    "PosTransactionRequest",
    "PosTransactionRequestLineItems",
    "PosTransactionRequestLocation",
    "PosTransactionResponse",
]


class PosTransactionRequest(ApiModel):
    """A POS transaction to overlay on camera footage"""

    amount: Annotated[float, Field(description="Transaction total amount")]
    currency: Annotated[str | None, Field(description="Uppercase ISO 4217 currency code, e.g. USD")] = None
    external_id: Annotated[
        str,
        Field(
            alias="externalId",
            description="Caller-supplied transaction id, unique per camera. Used for best-effort idempotency within a short window (in-memory, per-process; it resets on restart, so a retry after a restart or after the window elapses may create a duplicate event).",
        ),
    ]
    line_items: Annotated[
        list[PosTransactionRequestLineItems] | None, Field(alias="lineItems", description="Purchased line items")
    ] = None
    location: PosTransactionRequestLocation | None = None
    payment_types: Annotated[list[str] | None, Field(alias="paymentTypes", description="Payment method names")] = None
    timestamp: Annotated[
        int | None,
        Field(
            description="Transaction time in epoch milliseconds. Must be within the last 24 hours and no more than 5 minutes ahead of server time; out-of-range values are rejected. A value within the allowed skew is clamped to now."
        ),
    ] = None
    type: Annotated[Literal["sale", "refund"] | str, Field(description="Transaction type")]


class PosTransactionRequestLineItems(ApiModel):
    """POS transaction request line items"""

    quantity: Annotated[int, Field(description="Line item quantity")]
    title: Annotated[str, Field(description="Line item title")]


class PosTransactionRequestLocation(ApiModel):
    """POS transaction request location"""

    id: Annotated[str, Field(description="Location or register identifier")]
    name: Annotated[str | None, Field(description="Human-readable location or register name")] = None


class PosTransactionResponse(ApiModel):
    """Result of POS transaction ingestion"""

    created: Annotated[
        bool,
        Field(
            description="True when a new event was created; false when an event with the same externalId was already ingested (eventId echoes the existing one). Idempotency is best-effort - see the externalId description."
        ),
    ]
    event_id: Annotated[
        str | None, Field(alias="eventId", description="Id of the created (or previously created) event")
    ] = None

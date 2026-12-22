"""Point of sale transactions, overlaid on a camera's footage."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import ADDS
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import PosTransactionRequest, PosTransactionResponse


class PointOfSale(Resource, prefix="/pos/cameras/{camera_id}/transactions", tags=["pos"]):
    """Point of sale transactions, overlaid on a camera's footage."""

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def record(self, camera_id: str, transaction: Annotated[PosTransactionRequest, Json()]) -> PosTransactionResponse:
        """Record a point of sale transaction as an event of a camera.

        Protect overlays its details on the camera's recording. That's best
        effort: only where the camera was recording at the time, which a
        backdated transaction may be past. Success means the event was
        recorded, not that there's video. The API key needs write access to
        the camera. Protect answers 409 while it's still processing one with
        the same `externalId`: retry shortly. A retry after a Protect restart
        or a few minutes can record it twice.

        Args:
            camera_id: The ID of the camera that watches the till, from the
                camera list.
            transaction: Its `type` (`sale` or `refund`), your `externalId`
                for it, its amount, time and line items.
        """
        ...


class AsyncPointOfSale(AsyncResource, prefix="/pos/cameras/{camera_id}/transactions", tags=["pos"]):
    """Point of sale transactions, overlaid on a camera's footage."""

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def record(
        self, camera_id: str, transaction: Annotated[PosTransactionRequest, Json()]
    ) -> PosTransactionResponse:
        """Record a point of sale transaction as an event of a camera.

        Protect overlays its details on the camera's recording. That's best
        effort: only where the camera was recording at the time, which a
        backdated transaction may be past. Success means the event was
        recorded, not that there's video. The API key needs write access to
        the camera. Protect answers 409 while it's still processing one with
        the same `externalId`: retry shortly. A retry after a Protect restart
        or a few minutes can record it twice.

        Args:
            camera_id: The ID of the camera that watches the till, from the
                camera list.
            transaction: Its `type` (`sale` or `refund`), your `externalId`
                for it, its amount, time and line items.
        """
        ...

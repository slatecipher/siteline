"""Relays, whose outputs switch a door strike, gate or bell."""

from typing import Annotated, Literal

from clientx import AsyncResource, Json, Resource, Url, method
from clientx.tools import ToolOptions

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_GIVEN, SEND_SET
from siteline.protect.models import Relay, RelayPatch

# An output can unlock a door or open a gate: destructive, and a toggle does
# the opposite the second time.
_SWITCHES = ToolOptions(read_only=False, destructive=True, idempotent=False)
type _Output = Annotated[int, Url(ge=0)]
type _State = Annotated[Literal["on", "off"] | None, Json()]
type _Pulse = Annotated[int | None, Json(alias="pulseDuration", ge=0)]


class Relays(Resource, prefix="/relays", tags=["relays"]):
    """Relays, whose outputs switch a door strike, gate or bell."""

    @method.get("/{relay_id}")
    def get(self, relay_id: str) -> Relay:
        """Fetch one relay.

        It has its state, LED, and its inputs and outputs. Use it to see whether
        an output is on, before or after switching it with
        `relays_activate_output`. `relays_list` returns the same for every
        relay.

        Args:
            relay_id: The relay's ID, from the relay list.
        """
        ...

    @method.patch("/{relay_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, relay_id: str, changes: Annotated[RelayPatch, Json()]) -> Relay:
        """Change a relay's name or status LED, and keep the rest.

        Only the settings given change. It doesn't switch the relay's outputs:
        for that, use `relays_activate_output`. It returns the relay as it is
        now.

        Args:
            relay_id: The relay's ID, from the relay list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{relay_id}/outputs/{output_id}/activate", tool_options=_SWITCHES, dump_options=SEND_GIVEN)
    def activate_output(
        self,
        relay_id: str,
        output_id: _Output,
        state: _State = None,
        pulse_duration: _Pulse = None,
    ) -> None:
        """Switch one of a relay's outputs on or off, or toggle it.

        Whatever is wired to the output acts at once, such as a door strike
        unlocking or a gate opening. Protect answers 503 if the relay is
        offline.

        Args:
            relay_id: The relay's ID, from the relay list.
            output_id: The output's channel, 0 or 1.
            state: `on` or `off`; toggled if left out.
            pulse_duration: For `on`, milliseconds until it turns off again
                by itself; it stays on if left out or 0.
        """
        ...

    @method.get()
    def list(self) -> list[Relay]:
        """List every relay of the console's Protect.

        A relay switches what's wired to its outputs, such as a gate or a garage
        door. Each has its state, LED, and its inputs and outputs. Use it to
        find the relay and output to switch with `relays_activate_output`.
        """
        ...


class AsyncRelays(AsyncResource, prefix="/relays", tags=["relays"]):
    """Relays, whose outputs switch a door strike, gate or bell."""

    @method.get("/{relay_id}")
    async def get(self, relay_id: str) -> Relay:
        """Fetch one relay.

        It has its state, LED, and its inputs and outputs. Use it to see whether
        an output is on, before or after switching it with
        `relays_activate_output`. `relays_list` returns the same for every
        relay.

        Args:
            relay_id: The relay's ID, from the relay list.
        """
        ...

    @method.patch("/{relay_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, relay_id: str, changes: Annotated[RelayPatch, Json()]) -> Relay:
        """Change a relay's name or status LED, and keep the rest.

        Only the settings given change. It doesn't switch the relay's outputs:
        for that, use `relays_activate_output`. It returns the relay as it is
        now.

        Args:
            relay_id: The relay's ID, from the relay list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{relay_id}/outputs/{output_id}/activate", tool_options=_SWITCHES, dump_options=SEND_GIVEN)
    async def activate_output(
        self,
        relay_id: str,
        output_id: _Output,
        state: _State = None,
        pulse_duration: _Pulse = None,
    ) -> None:
        """Switch one of a relay's outputs on or off, or toggle it.

        Whatever is wired to the output acts at once, such as a door strike
        unlocking or a gate opening. Protect answers 503 if the relay is
        offline.

        Args:
            relay_id: The relay's ID, from the relay list.
            output_id: The output's channel, 0 or 1.
            state: `on` or `off`; toggled if left out.
            pulse_duration: For `on`, milliseconds until it turns off again
                by itself; it stays on if left out or 0.
        """
        ...

    @method.get()
    async def list(self) -> list[Relay]:
        """List every relay of the console's Protect.

        A relay switches what's wired to its outputs, such as a gate or a garage
        door. Each has its state, LED, and its inputs and outputs. Use it to
        find the relay and output to switch with `relays_activate_output`.
        """
        ...

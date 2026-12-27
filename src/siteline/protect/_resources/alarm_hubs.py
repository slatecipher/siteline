"""Alarm hubs, with wired sensors, keypads and outputs."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, Url, method
from clientx.tools import ToolOptions

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_GIVEN, SEND_SET
from siteline.protect.models import AlarmHubPatch, LinkStation

# An output drives what's wired to it, such as a bell: destructive, and a
# toggle does the opposite the second time.
_SWITCHES = ToolOptions(read_only=False, destructive=True, idempotent=False)
type _Output = Annotated[int, Url(ge=0)]
type _Enable = Annotated[bool | None, Json()]
type _Milliseconds = Annotated[int | None, Json(ge=0)]


class AlarmHubs(Resource, prefix="/alarm-hubs", tags=["alarm_hubs"]):
    """Alarm hubs, with wired sensors, keypads and outputs."""

    @method.get("/{alarm_hub_id}")
    def get(self, alarm_hub_id: str) -> LinkStation:
        """Fetch one alarm hub.

        It has its state, connectors, inputs and outputs.

        Args:
            alarm_hub_id: The alarm hub's ID, from the alarm hub list.
        """
        ...

    @method.patch("/{alarm_hub_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, alarm_hub_id: str, changes: Annotated[AlarmHubPatch, Json()]) -> LinkStation:
        """Rename an alarm hub.

        Its name is the only setting that can be changed here. It returns the
        alarm hub as it is now. To switch what's wired to it, such as a bell,
        use `alarm_hubs_trigger_output`.

        Args:
            alarm_hub_id: The alarm hub's ID, from the alarm hub list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{alarm_hub_id}/outputs/{output_id}/trigger", tool_options=_SWITCHES, dump_options=SEND_GIVEN)
    def trigger_output(
        self,
        alarm_hub_id: str,
        output_id: _Output,
        enable: _Enable = None,
        delay: _Milliseconds = None,
        duration: _Milliseconds = None,
    ) -> None:
        """Turn one of an alarm hub's outputs on or off, or toggle it.

        Whatever is wired to the output acts, such as a bell or a strobe.
        Protect answers 503 if the hub is offline.

        Args:
            alarm_hub_id: The alarm hub's ID, from the alarm hub list.
            output_id: The output's channel, from 0.
            enable: `true` to turn it on, `false` off; toggled if left out.
            delay: Milliseconds to wait before it acts.
            duration: Milliseconds to keep it on; 0 until turned off.
        """
        ...

    @method.get()
    def list(self) -> list[LinkStation]:
        """List every alarm hub of the console's Protect.

        Each has its state, connectors, inputs and outputs.
        """
        ...


class AsyncAlarmHubs(AsyncResource, prefix="/alarm-hubs", tags=["alarm_hubs"]):
    """Alarm hubs, with wired sensors, keypads and outputs."""

    @method.get("/{alarm_hub_id}")
    async def get(self, alarm_hub_id: str) -> LinkStation:
        """Fetch one alarm hub.

        It has its state, connectors, inputs and outputs.

        Args:
            alarm_hub_id: The alarm hub's ID, from the alarm hub list.
        """
        ...

    @method.patch("/{alarm_hub_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, alarm_hub_id: str, changes: Annotated[AlarmHubPatch, Json()]) -> LinkStation:
        """Rename an alarm hub.

        Its name is the only setting that can be changed here. It returns the
        alarm hub as it is now. To switch what's wired to it, such as a bell,
        use `alarm_hubs_trigger_output`.

        Args:
            alarm_hub_id: The alarm hub's ID, from the alarm hub list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.post("/{alarm_hub_id}/outputs/{output_id}/trigger", tool_options=_SWITCHES, dump_options=SEND_GIVEN)
    async def trigger_output(
        self,
        alarm_hub_id: str,
        output_id: _Output,
        enable: _Enable = None,
        delay: _Milliseconds = None,
        duration: _Milliseconds = None,
    ) -> None:
        """Turn one of an alarm hub's outputs on or off, or toggle it.

        Whatever is wired to the output acts, such as a bell or a strobe.
        Protect answers 503 if the hub is offline.

        Args:
            alarm_hub_id: The alarm hub's ID, from the alarm hub list.
            output_id: The output's channel, from 0.
            enable: `true` to turn it on, `false` off; toggled if left out.
            delay: Milliseconds to wait before it acts.
            duration: Milliseconds to keep it on; 0 until turned off.
        """
        ...

    @method.get()
    async def list(self) -> list[LinkStation]:
        """List every alarm hub of the console's Protect.

        Each has its state, connectors, inputs and outputs.
        """
        ...

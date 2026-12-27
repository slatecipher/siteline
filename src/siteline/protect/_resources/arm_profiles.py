"""Arm profiles and the alarm manager: arming and disarming Protect's alarm."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, Url, method
from clientx.tools import ToolOptions

from siteline._constants import ADDS, CHANGES
from siteline.protect._resources._common import SEND_GIVEN, SEND_SET
from siteline.protect.models import (
    ArmProfile,
    ArmProfileCreate,
    ArmProfileUpdate,
    ExternalArmProfile,
    ExternalArmProfilePatch,
    ExternalArmProfileRequest,
)

type _ExternalId = Annotated[str, Url(min_length=1, max_length=64, pattern=r"^[0-9A-Za-z-]+$")]
type _ProfileId = Annotated[str, Json(alias="armProfileId")]

# A webhook sets off whatever alarms listen for it, every time.
_ALARMS = ToolOptions(read_only=False, destructive=True, idempotent=False)


class ExternalArmProfiles(Resource, prefix="/external/arm-profiles", tags=["arm_profiles"]):
    """Arm profiles of an external alarm manager, when Protect uses one."""

    @method.get("/{profile_id}")
    def get(self, profile_id: _ExternalId) -> ExternalArmProfile:
        """Fetch one external arm profile: title, schedule, whether it's armed.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list:
                letters, digits and `-`, up to 64.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, profile: Annotated[ExternalArmProfileRequest, Json()]) -> ExternalArmProfile:
        """Create an arm profile in the external alarm manager.

        Only when Protect uses an external alarm manager.

        Args:
            profile: Its title, schedule, alarms, delays and PIN codes.
        """
        ...

    @method.patch("/{profile_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, profile_id: _ExternalId, changes: Annotated[ExternalArmProfilePatch, Json()]) -> ExternalArmProfile:
        """Change some of an external arm profile's settings, and keep the rest.

        Only the settings given change, and one given as `null` is cleared.
        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
            changes: The settings to change, such as `title` or `schedule`.
        """
        ...

    @method.delete("/{profile_id}", tool_options=CHANGES)
    def delete(self, profile_id: _ExternalId) -> None:
        """Delete an arm profile from the external alarm manager.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
        """
        ...

    @method.post("/{profile_id}/actions/arm", tool_options=CHANGES)
    def arm(self, profile_id: _ExternalId) -> ExternalArmProfile:
        """Arm an external profile: its sensors and cameras can set off alarms.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
        """
        ...

    @method.post("/{profile_id}/actions/disarm", tool_options=CHANGES)
    def disarm(self, profile_id: _ExternalId) -> ExternalArmProfile:
        """Disarm an external profile: no alarms from it until armed again.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
        """
        ...

    @method.get()
    def list(self) -> list[ExternalArmProfile]:
        """List the external alarm manager's arm profiles.

        Only when Protect uses an external alarm manager.
        """
        ...


class ArmProfiles(Resource, prefix="/arm-profiles", tags=["arm_profiles"]):
    """Arm profiles of Protect's own alarm manager, and arming the alarm."""

    external = ExternalArmProfiles()

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    def create(self, profile: Annotated[ArmProfileCreate, Json()]) -> ArmProfile:
        """Create an arm profile: what sets off the alarm and when.

        Only when Protect uses its own alarm manager.

        Args:
            profile: Its name, automations, schedules, whether to record
                everything while armed, and the delay before arming.
        """
        ...

    @method.patch("/{profile_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, profile_id: str, changes: Annotated[ArmProfileUpdate, Json()]) -> ArmProfile:
        """Change some of an arm profile's settings, and keep the rest.

        It changes what sets off the alarm and when. To arm or disarm it, use
        `arm_profiles_arm` or `arm_profiles_disarm`. Only the settings given
        change, but give a list such as `schedules` whole: Protect doesn't
        document whether it keeps the items left out. When Protect uses an
        external alarm manager, use `arm_profiles_external_edit` instead.

        Args:
            profile_id: The arm profile's ID, from the arm profile list.
            changes: The settings to change, such as `name` or `schedules`.
        """
        ...

    @method.delete("/{profile_id}", tool_options=CHANGES)
    def delete(self, profile_id: str) -> None:
        """Delete an arm profile of Protect's own alarm manager.

        To disarm the alarm but keep the profile, use `arm_profiles_disarm`.
        When Protect uses an external alarm manager, use
        `arm_profiles_external_delete` instead.

        Args:
            profile_id: The arm profile's ID, from the arm profile list.
        """
        ...

    @method.patch("/settings", tool_options=CHANGES, dump_options=SEND_GIVEN)
    def select(self, arm_profile_id: _ProfileId) -> None:
        """Choose the arm profile that arming the alarm uses.

        It takes effect the next time the alarm is armed. Only when Protect
        uses its own alarm manager.

        Args:
            arm_profile_id: The arm profile's ID, from the arm profile list.
        """
        ...

    @method.post("/enable", tool_options=CHANGES)
    def arm(self) -> None:
        """Arm the alarm, with the arm profile chosen with `select`.

        After the profile's activation delay, its sensors and cameras can set
        off alarms. Only when Protect uses its own alarm manager.
        """
        ...

    @method.post("/disable", tool_options=CHANGES)
    def disarm(self) -> None:
        """Disarm the alarm: nothing sets it off until it's armed again.

        Only when Protect uses its own alarm manager.
        """
        ...

    @method.get()
    def list(self) -> list[ArmProfile]:
        """List the arm profiles, with their automations and schedules.

        Only when Protect uses its own alarm manager.
        """
        ...


class AlarmManager(Resource, prefix="/alarm-manager", tags=["arm_profiles"]):
    """Protect's alarm manager, set off by webhooks."""

    @method.post("/webhook/{trigger_id}", tool_options=_ALARMS)
    def trigger(self, trigger_id: str) -> None:
        """Set off the alarms configured for a webhook trigger ID.

        Every alarm in Protect's alarm manager set up with this ID acts, such
        as sounding sirens or recording. Calling it again sets them off
        again.

        Args:
            trigger_id: The trigger ID, as set up on the alarms in Protect.
        """
        ...


class AsyncExternalArmProfiles(AsyncResource, prefix="/external/arm-profiles", tags=["arm_profiles"]):
    """Arm profiles of an external alarm manager, when Protect uses one."""

    @method.get("/{profile_id}")
    async def get(self, profile_id: _ExternalId) -> ExternalArmProfile:
        """Fetch one external arm profile: title, schedule, whether it's armed.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list:
                letters, digits and `-`, up to 64.
        """
        ...

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, profile: Annotated[ExternalArmProfileRequest, Json()]) -> ExternalArmProfile:
        """Create an arm profile in the external alarm manager.

        Only when Protect uses an external alarm manager.

        Args:
            profile: Its title, schedule, alarms, delays and PIN codes.
        """
        ...

    @method.patch("/{profile_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(
        self, profile_id: _ExternalId, changes: Annotated[ExternalArmProfilePatch, Json()]
    ) -> ExternalArmProfile:
        """Change some of an external arm profile's settings, and keep the rest.

        Only the settings given change, and one given as `null` is cleared.
        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
            changes: The settings to change, such as `title` or `schedule`.
        """
        ...

    @method.delete("/{profile_id}", tool_options=CHANGES)
    async def delete(self, profile_id: _ExternalId) -> None:
        """Delete an arm profile from the external alarm manager.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
        """
        ...

    @method.post("/{profile_id}/actions/arm", tool_options=CHANGES)
    async def arm(self, profile_id: _ExternalId) -> ExternalArmProfile:
        """Arm an external profile: its sensors and cameras can set off alarms.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
        """
        ...

    @method.post("/{profile_id}/actions/disarm", tool_options=CHANGES)
    async def disarm(self, profile_id: _ExternalId) -> ExternalArmProfile:
        """Disarm an external profile: no alarms from it until armed again.

        Only when Protect uses an external alarm manager.

        Args:
            profile_id: The profile's ID, from the external arm profile list.
        """
        ...

    @method.get()
    async def list(self) -> list[ExternalArmProfile]:
        """List the external alarm manager's arm profiles.

        Only when Protect uses an external alarm manager.
        """
        ...


class AsyncArmProfiles(AsyncResource, prefix="/arm-profiles", tags=["arm_profiles"]):
    """Arm profiles of Protect's own alarm manager, and arming the alarm."""

    external = AsyncExternalArmProfiles()

    @method.post(tool_options=ADDS, dump_options=SEND_SET)
    async def create(self, profile: Annotated[ArmProfileCreate, Json()]) -> ArmProfile:
        """Create an arm profile: what sets off the alarm and when.

        Only when Protect uses its own alarm manager.

        Args:
            profile: Its name, automations, schedules, whether to record
                everything while armed, and the delay before arming.
        """
        ...

    @method.patch("/{profile_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, profile_id: str, changes: Annotated[ArmProfileUpdate, Json()]) -> ArmProfile:
        """Change some of an arm profile's settings, and keep the rest.

        It changes what sets off the alarm and when. To arm or disarm it, use
        `arm_profiles_arm` or `arm_profiles_disarm`. Only the settings given
        change, but give a list such as `schedules` whole: Protect doesn't
        document whether it keeps the items left out. When Protect uses an
        external alarm manager, use `arm_profiles_external_edit` instead.

        Args:
            profile_id: The arm profile's ID, from the arm profile list.
            changes: The settings to change, such as `name` or `schedules`.
        """
        ...

    @method.delete("/{profile_id}", tool_options=CHANGES)
    async def delete(self, profile_id: str) -> None:
        """Delete an arm profile of Protect's own alarm manager.

        To disarm the alarm but keep the profile, use `arm_profiles_disarm`.
        When Protect uses an external alarm manager, use
        `arm_profiles_external_delete` instead.

        Args:
            profile_id: The arm profile's ID, from the arm profile list.
        """
        ...

    @method.patch("/settings", tool_options=CHANGES, dump_options=SEND_GIVEN)
    async def select(self, arm_profile_id: _ProfileId) -> None:
        """Choose the arm profile that arming the alarm uses.

        It takes effect the next time the alarm is armed. Only when Protect
        uses its own alarm manager.

        Args:
            arm_profile_id: The arm profile's ID, from the arm profile list.
        """
        ...

    @method.post("/enable", tool_options=CHANGES)
    async def arm(self) -> None:
        """Arm the alarm, with the arm profile chosen with `select`.

        After the profile's activation delay, its sensors and cameras can set
        off alarms. Only when Protect uses its own alarm manager.
        """
        ...

    @method.post("/disable", tool_options=CHANGES)
    async def disarm(self) -> None:
        """Disarm the alarm: nothing sets it off until it's armed again.

        Only when Protect uses its own alarm manager.
        """
        ...

    @method.get()
    async def list(self) -> list[ArmProfile]:
        """List the arm profiles, with their automations and schedules.

        Only when Protect uses its own alarm manager.
        """
        ...


class AsyncAlarmManager(AsyncResource, prefix="/alarm-manager", tags=["arm_profiles"]):
    """Protect's alarm manager, set off by webhooks."""

    @method.post("/webhook/{trigger_id}", tool_options=_ALARMS)
    async def trigger(self, trigger_id: str) -> None:
        """Set off the alarms configured for a webhook trigger ID.

        Every alarm in Protect's alarm manager set up with this ID acts, such
        as sounding sirens or recording. Calling it again sets them off
        again.

        Args:
            trigger_id: The trigger ID, as set up on the alarms in Protect.
        """
        ...

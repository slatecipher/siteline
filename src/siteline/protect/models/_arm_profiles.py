# ruff: noqa: D205, D209, D415, E501, W505
"""The UniFi Protect API's models of the `arm_profiles` area, from its OpenAPI spec.

Don't edit: `scripts/gen_models.py` writes this module (`make models`).
"""

from __future__ import annotations

from typing import Annotated, ClassVar, Literal

from pydantic import Discriminator, Field, Tag

from siteline._model_base import ApiModel, tag_of

__all__ = [
    "ArmDay",
    "ArmDayAllDay",
    "ArmDayIntervals",
    "ArmDayIntervalsRequest",
    "ArmDayRequest",
    "ArmEndOfDay",
    "ArmInterval",
    "ArmIntervalEnd",
    "ArmIntervalRequest",
    "ArmProfile",
    "ArmProfileCreate",
    "ArmProfileSelection",
    "ArmProfileUpdate",
    "ArmSchedule",
    "ArmTime",
    "ArmTimeRequest",
    "ExternalArmProfile",
    "ExternalArmProfilePatch",
    "ExternalArmProfilePatchPinCodes",
    "ExternalArmProfilePatchSchedule",
    "ExternalArmProfileRequest",
    "ExternalArmProfileRequestSchedule",
    "ExternalArmProfileSchedule",
    "OtherArmDay",
    "OtherArmDayRequest",
]


type ArmDay = Annotated[
    Annotated[ArmDayIntervals, Tag("ArmDayIntervals")]
    | Annotated[ArmDayAllDay, Tag("ArmDayAllDay")]
    | Annotated[OtherArmDay, Tag("OtherArmDay")],
    Discriminator(tag_of("type", "type", {"intervals": "ArmDayIntervals", "all_day": "ArmDayAllDay"}, "OtherArmDay")),
]
"""Arm day: one of its variants, by `type`; `OtherArmDay` for one siteline doesn't know."""


class ArmDayAllDay(ApiModel):
    """Arm day all day"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["all_day"] = "all_day"


class ArmDayIntervals(ApiModel):
    """Arm day intervals"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["intervals"] = "intervals"
    entries: list[ArmInterval]


class ArmDayIntervalsRequest(ApiModel):
    """Arm day intervals request"""

    _tags: ClassVar[tuple[str, ...]] = ("type",)

    type: Literal["intervals"] = "intervals"
    entries: list[ArmIntervalRequest]


type ArmDayRequest = Annotated[
    Annotated[ArmDayIntervalsRequest, Tag("ArmDayIntervalsRequest")]
    | Annotated[ArmDayAllDay, Tag("ArmDayAllDay")]
    | Annotated[OtherArmDayRequest, Tag("OtherArmDayRequest")],
    Discriminator(
        tag_of("type", "type", {"intervals": "ArmDayIntervalsRequest", "all_day": "ArmDayAllDay"}, "OtherArmDayRequest")
    ),
]
"""Arm day request: one of its variants, by `type`; `OtherArmDayRequest` for one siteline doesn't know."""


class ArmEndOfDay(ApiModel):
    """Arm end of day"""

    _tags: ClassVar[tuple[str, ...]] = (
        "hour",
        "minute",
    )

    hour: Literal[24] = 24
    minute: Literal[0] = 0


class ArmInterval(ApiModel):
    """Arm interval"""

    end: ArmTime
    start: ArmTime


type ArmIntervalEnd = ArmTimeRequest | ArmEndOfDay
"""Use 24:00 or 23:59 for end of day. UOS returns end of day as 23:59: the first of these it matches."""


class ArmIntervalRequest(ApiModel):
    """Arm interval request"""

    end: Annotated[
        ArmIntervalEnd, Field(description="Use 24:00 or 23:59 for end of day. UOS returns end of day as 23:59.")
    ]
    start: ArmTimeRequest


class ArmProfile(ApiModel):
    """Arm profile"""

    activation_delay: Annotated[
        Literal[0, 60000, 300000, 600000] | int,
        Field(
            alias="activationDelay",
            description="Activation delay in milliseconds. Allowed values: 0 (none), 60000 (1 min), 300000 (5 min), 600000 (10 min).",
        ),
    ]
    automations: Annotated[list[str], Field(description="List of automation IDs associated with this arm profile.")]
    created_at: Annotated[float, Field(alias="createdAt", description="Arm profile creation time.")]
    creator: Annotated[str | None, Field(description="The primary key of user")]
    id: Annotated[str, Field(description="The primary key of armProfile")]
    name: Annotated[str, Field(description="Name of the arm profile.")]
    record_everything: Annotated[
        bool,
        Field(alias="recordEverything", description="Whether to record everything when this arm profile is active."),
    ]
    schedules: Annotated[list[ArmSchedule], Field(description="List of arm schedules.")]
    updated_at: Annotated[float, Field(alias="updatedAt", description="Arm profile update time.")]


class ArmProfileCreate(ApiModel):
    """Arm profile create"""

    activation_delay: Annotated[
        Literal[0, 60000, 300000, 600000] | int,
        Field(
            alias="activationDelay",
            description="Activation delay in milliseconds. Allowed values: 0 (none), 60000 (1 min), 300000 (5 min), 600000 (10 min).",
        ),
    ]
    automations: Annotated[list[str], Field(description="List of automation IDs associated with this arm profile.")]
    name: Annotated[str, Field(description="Name of the arm profile.")]
    record_everything: Annotated[
        bool,
        Field(alias="recordEverything", description="Whether to record everything when this arm profile is active."),
    ]
    schedules: Annotated[list[ArmSchedule], Field(description="List of arm schedules.")]


class ArmProfileSelection(ApiModel):
    """Arm profile selection"""

    arm_profile_id: Annotated[str, Field(alias="armProfileId", description="The primary key of armProfile")]


class ArmProfileUpdate(ApiModel):
    """Arm profile update"""

    activation_delay: Annotated[
        Literal[0, 60000, 300000, 600000] | int | None,
        Field(
            alias="activationDelay",
            description="Activation delay in milliseconds. Allowed values: 0 (none), 60000 (1 min), 300000 (5 min), 600000 (10 min).",
        ),
    ] = None
    automations: Annotated[
        list[str] | None, Field(description="List of automation IDs associated with this arm profile.")
    ] = None
    name: Annotated[str | None, Field(description="Name of the arm profile.")] = None
    record_everything: Annotated[
        bool | None,
        Field(alias="recordEverything", description="Whether to record everything when this arm profile is active."),
    ] = None
    schedules: Annotated[list[ArmSchedule] | None, Field(description="List of arm schedules.")] = None


class ArmSchedule(ApiModel):
    """Arm schedule"""

    end: Annotated[str, Field(description="Cron expression for the end time.")]
    start: Annotated[str, Field(description="Cron expression for the start time.")]


class ArmTime(ApiModel):
    """Arm time"""

    hour: float
    minute: float


class ArmTimeRequest(ApiModel):
    """Arm time request"""

    hour: int
    minute: int


class ExternalArmProfile(ApiModel):
    """External arm profile"""

    activation_delay: Annotated[float | None, Field(description="Delay in seconds.")] = None
    active_breach_id: float | None = None
    alarm_ids: list[str]
    arms_without_pin: bool | None = None
    created_at: str
    created_by: str | None = None
    deactivation_delay: Annotated[float | None, Field(description="Delay in seconds.")] = None
    has_pin: bool | None = None
    id: str
    schedule: ExternalArmProfileSchedule | None = None
    skips_pin_lockout: bool | None = None
    state: Annotated[
        Literal["breached", "breaching", "armed", "disarmed", "arming"] | str,
        Field(
            description="External Alarm Manager profile arm state. Use this when `nvr.featureFlags.useExternalAlarmManager` is true. When it is false, see `nvr.armMode` for Local Alarm Manager profile arm state."
        ),
    ]
    state_promotion_due_at: str | None = None
    state_set_at: str | None = None
    title: str
    updated_at: str | None = None
    updated_by: str | None = None


class ExternalArmProfilePatch(ApiModel):
    """External arm profile patch"""

    activation_delay: Annotated[
        int | None, Field(description="Delay in seconds. Omit to retain the existing delay; use null to clear it.")
    ] = None
    alarm_ids: Annotated[
        list[str] | None,
        Field(description="Omit to retain the existing associations; use null or an empty array to clear them."),
    ] = None
    deactivation_delay: Annotated[
        int | None, Field(description="Delay in seconds. Omit to retain the existing delay; use null to clear it.")
    ] = None
    pin_code: Annotated[
        str | None,
        Field(
            description="Deprecated: use `pin_codes`. Sets or clears the PIN of a profile with at most one PIN; a profile with more is a conflict. Omit to retain the existing PIN; use null to clear it. Cannot be sent with `pin_codes`."
        ),
    ] = None
    pin_codes: Annotated[
        list[ExternalArmProfilePatchPinCodes] | None,
        Field(
            description="Replaces every PIN of the profile, in order. Omit to retain the existing PINs; use null or an empty array to clear them. Cannot be sent with `pin_code`."
        ),
    ] = None
    schedule: Annotated[
        ExternalArmProfilePatchSchedule | None,
        Field(description="Omit to retain the existing schedule; use null to clear it."),
    ] = None
    title: Annotated[str | None, Field(description="Omit to retain the existing title. A title cannot be cleared.")] = (
        None
    )


class ExternalArmProfilePatchPinCodes(ApiModel):
    """External arm profile patch pin codes"""

    code: Annotated[str, Field(description="Unique within the profile.")]
    title: Annotated[str, Field(description="Unique within the profile, ignoring case.")]


type ExternalArmProfilePatchSchedule = ExternalArmProfileRequestSchedule | None
"""Omit to retain the existing schedule; use null to clear it: the first of these it matches."""


class ExternalArmProfileRequest(ApiModel):
    """External arm profile request"""

    activation_delay: Annotated[int | None, Field(description="Delay in seconds.")] = None
    alarm_ids: list[str] | None = None
    deactivation_delay: Annotated[int | None, Field(description="Delay in seconds.")] = None
    pin_code: Annotated[
        str | None,
        Field(
            description='Deprecated: use `pin_codes`. Becomes a single PIN titled "PIN 1". Cannot be sent with `pin_codes`.'
        ),
    ] = None
    pin_codes: Annotated[
        list[ExternalArmProfilePatchPinCodes] | None,
        Field(description="Any of these PINs arms and disarms the profile. Cannot be sent with `pin_code`."),
    ] = None
    schedule: ExternalArmProfileRequestSchedule | None = None
    title: str


class ExternalArmProfileRequestSchedule(ApiModel):
    """External arm profile request schedule"""

    fri: ArmDayRequest | None = None
    mon: ArmDayRequest | None = None
    sat: ArmDayRequest | None = None
    sun: ArmDayRequest | None = None
    thu: ArmDayRequest | None = None
    tue: ArmDayRequest | None = None
    wed: ArmDayRequest | None = None


class ExternalArmProfileSchedule(ApiModel):
    """External arm profile schedule"""

    fri: ArmDay | None = None
    mon: ArmDay | None = None
    sat: ArmDay | None = None
    sun: ArmDay | None = None
    thu: ArmDay | None = None
    tue: ArmDay | None = None
    wed: ArmDay | None = None


class OtherArmDay(ApiModel):
    """A variant of `ArmDay` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["all_day", "intervals"]}})]


class OtherArmDayRequest(ApiModel):
    """A variant of `ArmDayRequest` siteline doesn't know yet: its common fields."""

    type: Annotated[str, Field(json_schema_extra={"not": {"enum": ["all_day", "intervals"]}})]

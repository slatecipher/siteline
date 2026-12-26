"""Sensors: contact, motion, leak, smoke, temperature and humidity."""

from typing import Annotated

from clientx import AsyncResource, Json, Resource, method

from siteline._constants import CHANGES
from siteline.protect._resources._common import SEND_SET
from siteline.protect.models import Sensor, SensorPatch


class Sensors(Resource, prefix="/sensors", tags=["sensors"]):
    """Sensors: contact, motion, leak, smoke, temperature and humidity."""

    @method.get("/{sensor_id}")
    def get(self, sensor_id: str) -> Sensor:
        """Fetch one sensor.

        It has its state, battery, mount type, readings, alarm and arm profile
        settings.

        Args:
            sensor_id: The sensor's ID, from the sensor list.
        """
        ...

    @method.patch("/{sensor_id}", tool_options=CHANGES, dump_options=SEND_SET)
    def edit(self, sensor_id: str, changes: Annotated[SensorPatch, Json()]) -> Sensor:
        """Change some of the sensor's settings, and keep the rest.

        They decide what it measures, how sensitive it is and when it's active,
        so a change can stop it setting off alarms. Only the settings given
        change, but give every field of a group such as `motion_settings`:
        Protect doesn't document whether it keeps those left out. See the
        current ones with `sensors_get`. It returns the sensor as it is now.

        Args:
            sensor_id: The sensor's ID, from the sensor list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    def list(self) -> list[Sensor]:
        """List every sensor of the console's Protect.

        Each has its state, battery, mount type, readings, alarm and arm profile
        settings.
        """
        ...


class AsyncSensors(AsyncResource, prefix="/sensors", tags=["sensors"]):
    """Sensors: contact, motion, leak, smoke, temperature and humidity."""

    @method.get("/{sensor_id}")
    async def get(self, sensor_id: str) -> Sensor:
        """Fetch one sensor.

        It has its state, battery, mount type, readings, alarm and arm profile
        settings.

        Args:
            sensor_id: The sensor's ID, from the sensor list.
        """
        ...

    @method.patch("/{sensor_id}", tool_options=CHANGES, dump_options=SEND_SET)
    async def edit(self, sensor_id: str, changes: Annotated[SensorPatch, Json()]) -> Sensor:
        """Change some of the sensor's settings, and keep the rest.

        They decide what it measures, how sensitive it is and when it's active,
        so a change can stop it setting off alarms. Only the settings given
        change, but give every field of a group such as `motion_settings`:
        Protect doesn't document whether it keeps those left out. See the
        current ones with `sensors_get`. It returns the sensor as it is now.

        Args:
            sensor_id: The sensor's ID, from the sensor list.
            changes: The settings to change, such as `name`.
        """
        ...

    @method.get()
    async def list(self) -> list[Sensor]:
        """List every sensor of the console's Protect.

        Each has its state, battery, mount type, readings, alarm and arm profile
        settings.
        """
        ...

from siteline import UniFiProtect
from siteline.protect.models import LightPatch

with UniFiProtect.from_config() as protect:
    light = next(light for light in protect.lights.list() if light.name == "Driveway")
    # PATCH /lights/{id}: only the settings given change
    light = protect.lights.edit(light.id, LightPatch(is_light_force_enabled=True))
    print(light.is_light_on)

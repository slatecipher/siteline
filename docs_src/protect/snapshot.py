from pathlib import Path

from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:
    camera = protect.cameras.list()[0]
    jpeg = protect.cameras.snapshot(camera.id, high_quality=True)  # GET /cameras/{id}/snapshot
    Path(f"{camera.name}.jpg").write_bytes(jpeg)

from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:
    siren = protect.sirens.list()[0]
    protect.sirens.test_sound(siren.id, volume=20)  # POST /sirens/{id}/test-sound

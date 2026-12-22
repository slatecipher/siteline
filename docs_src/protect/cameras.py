from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:  # the console `siteline setup` saved
    print("Protect", protect.info.get().application_version)  # GET /meta/info
    for camera in protect.cameras.list():  # GET /cameras
        print(f"{camera.name}: {camera.type}, {camera.state}")

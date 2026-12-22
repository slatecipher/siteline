from siteline import UniFiProtect

with UniFiProtect.from_config() as protect:
    camera = protect.cameras.list()[0]
    streams = protect.cameras.create_rtsps_streams(
        camera.id, ["high"]
    )  # POST /cameras/{id}/rtsps-stream
    print(streams.high)  # **********
    if streams.high:
        url = streams.high.get_secret_value()  # hand it to your recorder, never to a log

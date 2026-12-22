from siteline import UniFiNetwork

with UniFiNetwork.from_config() as api:  # the console `siteline setup` saved, with its key pin
    site = api.sites.default()  # GET /sites?filter=internalReference.eq('default')
    for device in api.devices.iter(site.id):  # every page of GET /sites/{id}/devices
        print(f"{device.name}: {device.model}, {device.state}")

    guests = api.clients.list(site.id, filter="access.type.eq('GUEST')", limit=0)
    print(f"{guests.total_count} guests connected")

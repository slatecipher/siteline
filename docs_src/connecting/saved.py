from siteline import UniFiNetwork

with UniFiNetwork.from_config() as api:  # the default console, or from_config("office")
    print(api.info.get().application_version)

import os

from siteline import ApiKey, UniFiSiteManager

with UniFiSiteManager(auth=ApiKey(os.environ["UNIFI_SITE_MANAGER_KEY"])) as site_manager:
    for host in site_manager.hosts.iter():
        print(host)  # serial_number=Secret('**********'), and so on
        state = host.reported_state
        if state and state.hardware and state.hardware.serial_number:
            print(state.hardware.serial_number.get_secret_value())  # the serial number itself

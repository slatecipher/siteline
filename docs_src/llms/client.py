import os

from clientx import StatusError
from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network import api_error
from siteline.network.filters import field
from siteline.network.models import ApiError

# A console on the LAN: the API key and the key pin `siteline trust` printed, from the environment.
# UniFiNetwork.from_config() does the same for a console `siteline setup` saved.
api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    # Most methods take a site's UUID: "default" isn't one.
    site = api.sites.default()

    # One page is a Page[T]; iter() yields every item; limit=0 counts without items.
    offline = field("state").eq("OFFLINE")
    print(api.devices.list(site.id, filter=offline, limit=0).total_count, "devices offline")
    for device in api.devices.iter(site.id):
        print(device.name, device.state)

    # edit() changes the named settings and keeps the rest, even ones siteline doesn't know.
    for network in api.networks.iter(site.id, filter="name.eq('Cameras')"):
        api.networks.edit(site.id, network.id, {"vlan_id": 31})

    # A 4xx or 5xx raises clientx.StatusError; api_error() says who refused, and why.
    try:
        api.sites.find("Office")
    except LookupError:
        print("No site named Office")
    except StatusError as error:
        if isinstance(reason := api_error(error), ApiError):
            print(reason.code, reason.message)

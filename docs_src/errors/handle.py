import os
from uuid import UUID

from clientx import StatusError
from siteline import ApiKey, UniFiNetwork, console_key
from siteline.network import api_error
from siteline.network.models import ApiError, ConnectorError, ConsoleError

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
with api:
    site = api.sites.default()
    try:
        api.devices.get(site.id, UUID(int=0))
    except StatusError as error:
        match api_error(error):
            case ApiError(code="api.resource-not-found"):
                print("No such device")
            case ApiError(message=message, request_id=request_id):
                print(f"UniFi Network said: {message} (request {request_id})")
            case ConsoleError():
                print("The console refused the API key")
            case ConnectorError(http_status_code=429):
                print("Too many requests through the cloud connector")
            case _:
                raise

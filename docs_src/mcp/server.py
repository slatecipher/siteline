import os

from siteline import ApiKey, AsyncUniFiNetwork, AsyncUniFiProtect, console_key
from siteline.mcp import create_server

auth = ApiKey(os.environ["UNIFI_API_KEY"])
verify = console_key(os.environ["UNIFI_KEY_PIN"])
server = create_server(
    network=AsyncUniFiNetwork.local("192.168.1.1", auth=auth, verify=verify),
    protect=AsyncUniFiProtect.local("192.168.1.1", auth=auth, verify=verify),
    areas=["network.devices", "network.sites", "protect.cameras"],
    access={"network": "write", "protect": "read"},
)

if __name__ == "__main__":
    server.run()

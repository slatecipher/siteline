import os

from clientx.tools import list_tools
from siteline import ApiKey, UniFiNetwork, console_key

api = UniFiNetwork.local(
    "192.168.1.1",
    auth=ApiKey(os.environ["UNIFI_API_KEY"]),
    verify=console_key(os.environ["UNIFI_KEY_PIN"]),
)
tools = [tool for tool in list_tools(api) if tool.read_only]
for tool in tools:
    print(tool.name, tool.description.splitlines()[0])

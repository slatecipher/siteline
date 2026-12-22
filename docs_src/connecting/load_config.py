from siteline import ApiKey, UniFiNetwork
from siteline.config import LocalConsole, load_config

configs = load_config()  # the consoles `siteline setup` saved, by name
for name, console in configs.items():
    where = console.host if isinstance(console, LocalConsole) else console.console_id
    print(f"{name}: {where}")

console = configs.default
if isinstance(console, LocalConsole):
    auth = ApiKey(console.api_key)
    with UniFiNetwork.local(
        console.host, auth=auth, port=console.port, verify=console.verify
    ) as api:
        print(api.info.get().application_version)

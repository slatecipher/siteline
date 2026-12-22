from clientx import StatusError
from siteline import UniFiProtect
from siteline.protect import protect_error
from siteline.protect.models import ConsoleError, ProtectError

with UniFiProtect.from_config() as protect:
    camera = protect.cameras.list()[0]
    try:
        session = protect.cameras.start_talkback(camera.id)
    except StatusError as error:
        match protect_error(error):
            case ProtectError(name=name, error=reason):
                print(f"Protect said: {reason} ({name})")
            case ConsoleError():
                print("The console refused the API key")
            case None if error.response.status_code == 409:  # no body
                print("Someone is already talking through", camera.name)
            case _:
                raise

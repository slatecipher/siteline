"""The devices on an account's consoles, grouped by console."""

from typing import Annotated

from pydantic import Field

from siteline._model_base import ApiModel
from siteline.site_manager.models._common import Text, Time


class Device(ApiModel):
    """A UniFi device adopted by one of the account's consoles."""

    id: str
    mac: Annotated[Text, Field(description="Its MAC address, 12 hexadecimal digits without separators.")] = None
    name: Text = None
    model: Annotated[Text, Field(description="Its product name, such as `U6 Mesh`.")] = None
    shortname: Annotated[Text, Field(description="Its model code, such as `U6M`.")] = None
    ip: Annotated[Text, Field(description="Its address on the site's network.")] = None
    product_line: Annotated[Text, Field(alias="productLine", description="Such as `network` or `protect`.")] = None
    status: Annotated[Text, Field(description="Such as `online` or `offline`.")] = None
    version: Annotated[Text, Field(description="Its firmware version.")] = None
    firmware_status: Annotated[Text, Field(alias="firmwareStatus", description="Such as `upToDate`.")] = None
    update_available: Annotated[Text, Field(alias="updateAvailable", description="The firmware it can update to.")] = (
        None
    )
    is_console: Annotated[bool, Field(alias="isConsole")] = False
    is_managed: Annotated[bool, Field(alias="isManaged")] = False
    startup_time: Annotated[Time, Field(alias="startupTime", description="When it last started, in UTC.")] = None
    adoption_time: Annotated[Time, Field(alias="adoptionTime", description="When it was adopted, in UTC.")] = None
    note: Text = None


class HostDevices(ApiModel):
    """The devices of one console, as the API groups them."""

    host_id: Annotated[str, Field(alias="hostId")]
    host_name: Annotated[Text, Field(alias="hostName")] = None
    devices: list[Device] = []
    updated_at: Annotated[Time, Field(alias="updatedAt", description="When this list was last refreshed, in UTC.")] = (
        None
    )

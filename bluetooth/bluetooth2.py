"""
Example for a BLE 4.0 Server
"""
import sys
import logging
import asyncio
import threading
from struct import pack, unpack

from typing import Any, Union

from bless import (  # type: ignore
    BlessServer,
    BlessGATTCharacteristic,
    GATTCharacteristicProperties,
    GATTAttributePermissions,
)

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(name=__name__)

# NOTE: Some systems require different synchronization methods.
trigger: Union[asyncio.Event, threading.Event]
if sys.platform in ["darwin", "win32"]:
    trigger = threading.Event()
else:
    trigger = asyncio.Event()


def read_request(characteristic: BlessGATTCharacteristic, **kwargs) -> bytearray:
    logger.debug(f"Reading {characteristic.value}")
    return characteristic.value


def write_request(characteristic: BlessGATTCharacteristic, value: Any, **kwargs):
    characteristic.value = value
    logger.debug(f"Char value set to {characteristic.value}")
    if characteristic.value == b"\x0f":
        logger.debug("NICE")
        trigger.set()


async def run(loop):
    trigger.clear()
    # Instantiate the server
    my_service_name = "Levi Mac"
    server = BlessServer(name=my_service_name, loop=loop)
    server.read_request_func = read_request
    server.write_request_func = write_request

    # Add Service
    my_service_uuid = "A07498CA-AD5B-474E-940D-16F1FBE7E8CD"
    await server.add_new_service(my_service_uuid)

    # Add a Characteristic to the service
    my_char_uuid = "51FF12BB-3ED8-46E5-B4F9-D64E2FEC021B"
    char_flags = (
        GATTCharacteristicProperties.read
        | GATTCharacteristicProperties.write
        | GATTCharacteristicProperties.indicate
    )
    permissions = GATTAttributePermissions.readable | GATTAttributePermissions.writeable
    await server.add_new_characteristic(
        my_service_uuid, my_char_uuid, char_flags, None, permissions
    )

    await server.start()
    server.write_request(my_char_uuid, pack('I', 4))
    # logger.debug("Advertising")
    # logger.info(f"Write '0xF' to the advertised characteristic: {my_char_uuid}")
    # if trigger.__module__ == "threading":
    #     trigger.wait()
    # else:
    #     await trigger.wait()

    # await asyncio.sleep(2)
    # logger.debug("Updating")


    try:
        # Wait for a keyboard interrupt
        await asyncio.Event().wait()  # This line keeps the event loop running
    except KeyboardInterrupt:
        logger.info("Keyboard interrupt received, stopping server...")

    # This will execute only after Ctrl+C is pressed
    await server.stop()


loop = asyncio.get_event_loop()
loop.run_until_complete(run(loop))
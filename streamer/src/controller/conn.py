import asyncio
from bleak import BleakScanner, BleakClient
from uuid import UUID
from typing import Callable, List

from bleak.backends.characteristic import BleakGATTCharacteristic

from .conn_types import Button, ControllerState, ControllerWrite, Hat, Command, StickWrite, ButtonType

CONTROLLER_DEVICE_NAME="NX_USB_DEVICE"
CONTROLLER_SERVICE_UUID=UUID("a2920393bbbb6cb28e4e7e54945c4088")
CONTROLLER_STATE_CHAR_UUID=UUID("31ac59929fc58784d14e72c569b9a62c")
BUTTON_CHAR_UUID=UUID("75c76f70c8dff385694427a8d0cce653")

CONTROLLER_PROTOCOL_VERSION=0

"""
A connection to the controller over bluetooth low energy
"""
class ControllerConnection:
    def __init__(self):
        self.client: BleakClient | None = None
        self._subscribed: bool = False
        self._last_sub_read: ControllerState | None = None
        self._disconnected = asyncio.Event()

    def on_disconnect(self, client: BleakClient):
        if self.client is not client:
            return

        self.client = None
        self._disconnected.set()
        self._subscribed = False
        self._last_sub_read = None
        print("Device disconnected")

    async def attempt_discover_and_connect(self):
        print("Attempting controller connect")
        device = await BleakScanner.find_device_by_name(name=CONTROLLER_DEVICE_NAME)

        if device is None:
            return

        client = BleakClient(address_or_ble_device=device, disconnected_callback=self.on_disconnect)
        self._disconnected.clear()
        self.client = client
        await client.connect()

        if self.client is client and client.is_connected:
            print(f"Hooray! Connected successfully. name={client.name} address={client.address}")
        else:
            print("Connection failed")

    """
    Blocks until the controller disconnects
    """
    async def wait_until_disconnected(self) -> None:
        if self.client is not None and self.client.is_connected:
            await self._disconnected.wait()

    """
    Disconnects from the peer device and sends disconnect notifications
    """
    async def shutdown(self):
        client = self.client
        if client is None:
            return

        await client.disconnect()
        self.on_disconnect(client)

    """
    Reads the current state of the connected controller. Provides all buttons pressed.
    """
    async def get_state(self) -> ControllerState | None:
        if not self.client or not self.client.is_connected:
            return None

        if self._subscribed and self._last_sub_read:
            return self._last_sub_read

        res = await self.client.read_gatt_char(CONTROLLER_STATE_CHAR_UUID)
        return self._bytestream_to_state(res)

    """
    Calls the callback with the new state when an update is received from the controller.
    """
    async def subscribe_state(self, cb: Callable[[ControllerState], None]):
        if not self.client or not self.client.is_connected:
            return None

        def callback(char: BleakGATTCharacteristic, bytes: bytearray):
            state = self._bytestream_to_state(bytes)
            self._last_sub_read = state
            cb(state)

        self._subscribed = True
        await self.client.start_notify(CONTROLLER_STATE_CHAR_UUID, callback)

    """
    Disables receiving updates from the connected controller.
    """
    async def unsubscribe_state(self):
        if not self.client or not self.client.is_connected:
            return None

        await self.client.stop_notify(CONTROLLER_STATE_CHAR_UUID)
        self._subscribed = False
        self._last_sub_read = None

    """
    Given the list of commands to send the controller, deserializes and send
    to the controller according to the controller protocol.
    """
    async def write_controller(self, inputs: List[ControllerWrite]):
        if not self.client or not self.client.is_connected or len(inputs) == 0:
            return None

        data = bytearray([CONTROLLER_PROTOCOL_VERSION])
        
        for inp in inputs:
            data.extend(inp.command.value.to_bytes(1, 'little'))
            if inp.command == Command.BUTTON_COMMAND and inp.input:
                if isinstance(inp.input.value, Button):
                    data.extend(ButtonType.BUTTON.value.to_bytes(4, 'little'))
                    data.extend(inp.input.value.value.to_bytes(2, 'little'))
                    data.extend(b"\x00\x00")
                    data.extend(inp.input.duration_ms.to_bytes(4, 'little'))
                elif isinstance(inp.input.value, Hat):
                    data.extend(ButtonType.HAT.value.to_bytes(4, 'little'))
                    data.extend(inp.input.value.value.to_bytes(2, 'little'))
                    data.extend(b"\x00\x00")
                    data.extend(inp.input.duration_ms.to_bytes(4, 'little'))
                elif isinstance(inp.input.value, StickWrite) and inp.input.value.stick == 'l':
                    data.extend(ButtonType.L_STICK_POS.value.to_bytes(4, 'little'))
                    data.extend(inp.input.value.x.to_bytes(2, 'little'))
                    data.extend(inp.input.value.y.to_bytes(2, 'little'))
                    data.extend(inp.input.duration_ms.to_bytes(4, 'little'))
                elif isinstance(inp.input.value, StickWrite) and inp.input.value.stick == 'r':
                    data.extend(ButtonType.R_STICK_POS.value.to_bytes(4, 'little'))
                    data.extend(inp.input.value.x.to_bytes(2, 'little'))
                    data.extend(inp.input.value.y.to_bytes(2, 'little'))
                    data.extend(inp.input.duration_ms.to_bytes(4, 'little'))
                else:
                    raise ValueError("Invalid Controller Input")

        await self.client.write_gatt_char(BUTTON_CHAR_UUID, data)
        

    """
    Deserializes bytes to controller state object according to the controller protocol.
    """
    def _bytestream_to_state(self, bytes: bytearray):
        button_bitmap = int.from_bytes(bytes[:2], byteorder="little")
        hat_pos = bytes[2]
        left_stick = (bytes[3], bytes[4])
        right_stick = (bytes[5], bytes[6])

        pressed_buttons: List[Button] = []
        for button in Button:
            if button_bitmap & button.value:
                pressed_buttons.append(button)


        cont_state = ControllerState(
                left_stick_pos=left_stick,
                right_stick_pos=right_stick,
                hat_direction=Hat(hat_pos),
                pressed_buttons=pressed_buttons
        )
        return cont_state

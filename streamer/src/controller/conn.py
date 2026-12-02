import asyncio
from bleak import BleakScanner, BleakClient

CONTROLLER_DEVICE_NAME="NX_USB_DEVICE"

"""
A connection to the controller over bluetooth low energy
"""
class ControllerConnection:
    def __init__(self):
        self.client: BleakClient | None = None

    def on_disconnect(self, client: BleakClient):
        self.client = None
        print("Device disconnected")
        pass

    async def attempt_discover_and_connect(self):
        print("Attempting controller connect")
        device = await BleakScanner.find_device_by_name(name=CONTROLLER_DEVICE_NAME) 
        
        if device is None:
            return

        self.client = BleakClient(address_or_ble_device=device, disconnected_callback=self.on_disconnect)
        await self.client.connect()

        if self.client.is_connected:
            print(f"Hooray! Connected successfully. name={self.client.name} address={self.client.address}")
        else:
            print("Connection failed")
        
        pass

    async def shutdown(self):
        if self.client is None:
            return
        
        await self.client.disconnect()
        self.client = None

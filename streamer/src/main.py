import asyncio
from .controller.controller import Controller

async def main():
    controller = Controller()
    await controller.start()

asyncio.run(main())

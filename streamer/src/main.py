import asyncio
from .controller.conn import ControllerConnection

async def main():
    conn = ControllerConnection()
    await conn.attempt_discover_and_connect()

    await conn.subscribe_state(lambda state: print(state))



asyncio.run(main())

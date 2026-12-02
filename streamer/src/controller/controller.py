from .conn import ControllerConnection

"""
A connection to the NX Control microcontroller and a wrapper around
sending commands and reading the state
"""
class Controller:

    def __init__(self):
        self.conn: ControllerConnection | None = None

    async def start(self):
        self.conn = ControllerConnection()
        await self.conn.attempt_discover_and_connect()

    pass

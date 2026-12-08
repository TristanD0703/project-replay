import asyncio
from .controller.conn import ControllerConnection
from .controller.conn_types import Button, Command, ControllerInput, ControllerWrite, Hat, StickWrite


async def exercise_controller(conn: ControllerConnection) -> None:
    stick_positions = ((128, 0), (255, 128), (128, 255), (0, 128))
    inputs: list[Button | Hat | StickWrite] = [
        button for button in Button if button not in (Button.HOME, Button.CAPTURE)
    ]
    inputs.extend(direction for direction in Hat if direction is not Hat.CENTER)
    inputs.extend(StickWrite(x=x, y=y, stick="l") for x, y in stick_positions)
    inputs.extend(StickWrite(x=x, y=y, stick="r") for x, y in stick_positions)

    for index, value in enumerate(inputs):
        if index > 0:
            await asyncio.sleep(2)

        command = ControllerWrite(
            command=Command.BUTTON_COMMAND,
            input=ControllerInput(value=value, duration_ms=100),
        )
        await conn.write_controller([command])


async def main():
    conn = ControllerConnection()
    try:
        await conn.attempt_discover_and_connect()
        await conn.subscribe_state(print)
        async with asyncio.TaskGroup() as tasks:
            input_sequence = tasks.create_task(exercise_controller(conn))
            await conn.wait_until_disconnected()
            input_sequence.cancel()
    finally:
        await conn.shutdown()


asyncio.run(main())

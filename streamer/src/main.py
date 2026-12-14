import asyncio
import signal

from .capture.manager import CaptureManager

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
    cap = CaptureManager()
    devices = cap.get_available_devices()
    print(devices)
    cap.begin_stream(
        video_width_px=1920,
        video_height_px=1080,
        framerate_hz=30,
        video_bitrate_kb=4500,
        audio_bitrate_kb=128,
        video_device="0",
        audio_device="1",
    )


    conn = ControllerConnection()
    loop = asyncio.get_running_loop()
    main_task = asyncio.current_task()
    assert main_task is not None
    stopping = False

    def request_shutdown() -> None:
        nonlocal stopping
        if not stopping:
            stopping = True
            main_task.cancel()

    signals = (signal.SIGINT, signal.SIGTERM)
    for sig in signals:
        loop.add_signal_handler(sig, request_shutdown)

    try:
        await conn.attempt_discover_and_connect()
        await conn.subscribe_state(print)
        async with asyncio.TaskGroup() as tasks:
            input_sequence = tasks.create_task(exercise_controller(conn))
            await conn.wait_until_disconnected()
            input_sequence.cancel()
    except asyncio.CancelledError:
        if not stopping:
            raise
        print("Gracefully shutting down...")
    finally:
        stopping = True
        try:
            await conn.shutdown()
        finally:
            for sig in signals:
                loop.remove_signal_handler(sig)


asyncio.run(main())

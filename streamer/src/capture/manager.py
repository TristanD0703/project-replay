import sys
import subprocess
import re
from dataclasses import dataclass
from typing import List, Tuple
from shutil import which

PLATFORM_LINUX='linix'
PLATFORM_WINDOWS='win32'
PLATFORM_MAC='darwin'

@dataclass
class DeviceList:
    """
    Holds audio and video device descriptors
    Each item in the list includes a tuple.
    First value is the name, second value is the value you pass to reference that device
    """
    audio: List[Tuple[str, str]]
    video: List[Tuple[str, str]]


class CaptureManager:
    # manages PyAV/FFMPEG
    # Starts the FFMPEG stream based on device
    # Stops the FFMPEG stream
    # Check if the stream is connected
    # Get available devices
    # Handle stream failures
    # Possible handling of network/performance conditions (throttle if not enough frames)
    
    def __init__(self):
        path = which("ffmpeg")
        if not path:
            raise RuntimeError("FFMPEG is not installed.")

    def get_available_devices(self) -> DeviceList:
        command = []
        if sys.platform == PLATFORM_MAC:
            return self._get_available_devices_mac()

        raise RuntimeError(f"Unsupported platform: {sys.platform}")

    def begin_stream(
            self, 
            video_width: int, 
            video_height: int, 
            framerate: int,
            bitrate: int,
            video_device: str,
            audio_device: str,
    ):
        pass

    def end_stream(self):
        pass

    def _get_available_devices_mac(self) -> DeviceList:
        output = subprocess.run(
            [
                'ffmpeg', 
                '-hide_banner', 
                '-f', 
                'avfoundation',
                '-list_devices',
                'true',
                '-i',
                '""',
            ],
            capture_output=True,
            text=True
        )
        lines = output.stderr.splitlines()

        audio_devices = []
        video_devices = []
        device_type = None
        for line in lines:
            if 'audio' in line:
                device_type = 'audio'
                continue
            elif 'video' in line:
                device_type = 'video'
                continue
            elif device_type is None:
                continue

            pattern = re.compile(r"\[(?P<index>\d+)\][ \t]+(?P<name>.+)")
            matches = pattern.search(line)
            if not matches:
                continue

            device = (matches.group("name"), matches.group("index"))
            if device_type == 'audio':
                audio_devices.append(device)
            elif device_type == 'video':
                video_devices.append(device)

        res = DeviceList(audio=audio_devices, video=video_devices)
        return res

    def _get_available_devices_linux(self):
        pass

    def _get_available_devices_win(self):
        pass


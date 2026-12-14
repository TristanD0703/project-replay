import sys
import subprocess
import re
from dataclasses import dataclass
from typing import List, Tuple
from shutil import which

PLATFORM_LINUX='linix'
PLATFORM_WINDOWS='win32'
PLATFORM_MAC='darwin'

MAC_FFMPEG_VIDEO_CODEC='h264_videotoolbox'
MAC_FFMPEG_AUDIO_CODEC='aac'
MAC_VIDEO_BACKEND='avfoundation'

PIXEL_FORMAT='yuv420p'
FFMPEG_VIDEO_FORMAT='flv'
STREAM_DESTINATION="test.flv"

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
            video_width_px: int, 
            video_height_px: int, 
            framerate_hz: int,
            video_bitrate_kb: int,
            audio_bitrate_kb: int,
            video_device: str,
            audio_device: str,
    ):
        input = f"{video_device}:{audio_device}"
        video_size = f"{video_width_px}x{video_height_px}"
        video_bitrate = f"{video_bitrate_kb}k"
        audio_bitrate = f"{audio_bitrate_kb}k"
        i_frame_rate = f"{framerate_hz}"
        framerate = f"{framerate_hz}"
        
        args = [
            "ffmpeg", 
            "-f", MAC_VIDEO_BACKEND, 
            '-framerate', framerate,
            "-video_size", video_size,
            "-i", input,
            "-c:v", MAC_FFMPEG_VIDEO_CODEC,
            "-b:v", video_bitrate,
            "-g", i_frame_rate,
            "-pix_fmt", PIXEL_FORMAT,
            "-c:a", MAC_FFMPEG_AUDIO_CODEC,
            "-b:a", audio_bitrate,
            "-f", FFMPEG_VIDEO_FORMAT,
            "-af", "aresample=async=1000:first_pts=0",
            STREAM_DESTINATION
        ]
        self.ffmpeg_proc = subprocess.Popen(args)
        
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


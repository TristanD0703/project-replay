from enum import Enum
from dataclasses import dataclass
from typing import Tuple, List, Literal

class Button(Enum):
    Y           = 0x01
    B           = 0x02
    A           = 0x04
    X           = 0x08
    L_BUMP      = 0x10
    R_BUMP      = 0x20
    ZL          = 0x40
    ZR          = 0x80
    MINUS       = 0x100
    PLUS        = 0x200
    L_STICK     = 0x400
    R_STICK     = 0x800
    HOME        = 0x1000
    CAPTURE     = 0x2000

class Hat(Enum):
    TOP          = 0x00
    TOP_RIGHT    = 0x01
    RIGHT        = 0x02
    BOTTOM_RIGHT = 0x03
    BOTTOM       = 0x04
    BOTTOM_LEFT  = 0x05
    LEFT         = 0x06
    TOP_LEFT     = 0x07
    CENTER       = 0x08

class ButtonType(Enum):
    BUTTON      = 0x00
    HAT         = 0x01
    L_STICK_POS = 0x02
    R_STICK_POS = 0x03

class Command(Enum):
    CONTROLLER_RESET    = 0X00
    RELINQUISH_WRITE    = 0X01
    BUTTON_COMMAND      = 0X02

@dataclass
class ControllerState:
    pressed_buttons: List[Button]
    hat_direction: Hat
    left_stick_pos: Tuple[int, int]
    right_stick_pos: Tuple[int, int]

@dataclass
class StickWrite:
    x: int
    y: int
    stick: Literal["l", "r"]

STICK_CENTER=128
STICK_MAX=255

@dataclass
class ControllerInput:
    value: Button | Hat | StickWrite
    duration_ms: int

@dataclass
class ControllerWrite:
    command: Command
    input: ControllerInput | None


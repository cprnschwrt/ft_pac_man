from abc import ABC, abstractmethod
from pathlib import Path
from enum import IntEnum
import pyray as pr


class Status(IntEnum):
    ALIVE = 1
    CHASE = 2
    FRIGHT = 3
    BLINK = 4
    EYES = 5


class Dir(IntEnum):
    STOP = 92
    UP = 265
    RIGHT = 262
    DOWN = 264
    LEFT = 263


class Entity(ABC):
    def __init__(self, status, pos, face) -> None:
        # position
        self.corr = 48  # pixels / column or row
        self.speed = 3  # how many pixels / frame it moves
        self.coord = pos  # coordinates for the maze list
        self.pos = self.adjust_coord(pos)  # pixel position
        
        # entity's state
        self.mode = status
        self.face_dir = face
        self.initial_state = {
            "pos": self.pos,
            "coord": self.coord,
        }

    def adjust_coord(self, coord: tuple[int, int]) -> tuple[int, int]:
        """Converts from maze list coordinates to pixels coordinates."""
        return ((coord[1] * self.corr), (coord[0] * self.corr))

    def collision(self, other_pos: tuple[int, int], dist: float) -> bool:
        """Check if entity collided with another element."""
        dx = abs(self.pos[0] - other_pos[0])
        dy = abs(self.pos[1] - other_pos[1])
        return dx <= dist and dy <= dist

    def respawn(self) -> None:
        """Resets initial position and speed."""
        for name, value in self.initial_state.items():
            setattr(self, name, value)
        self.speed = 3

    @abstractmethod
    def update(self) -> None:
        ...

    @abstractmethod
    def next_move(self) -> None:
        ...

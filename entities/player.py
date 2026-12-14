from .entity import Status, Dir, Entity
# from enum import IntEnum
from pathlib import Path
import pyray as pr


# class Dir(IntEnum):
#     STOP = 92
#     UP = 265
#     RIGHT = 262
#     DOWN = 264
#     LEFT = 263


class Player(Entity):
    def __init__(self, maze: list[list[int]]) -> None:
        pos = ((len(maze) - 1) // 2, (len(maze[0]) - 1) // 2)
        super().__init__(Status.ALIVE, pos, Dir.RIGHT)
        self.movement = Dir.STOP
        self.maze = maze 

    def update(self, move: int) -> None:
        """
        Updates player's position / direction according to
        key pressed and maze wall openings.

        Parameters
        ----------
        move: int
            Key pressed.
        """
        tile = self.maze[self.coord[0]][self.coord[1]]
        if ((move == Dir.UP and tile & 1 == 0) or
            (move == Dir.RIGHT and tile & 2 == 0) or
            (move == Dir.DOWN and tile & 4 == 0) or
            (move == Dir.LEFT and tile & 8 == 0) or
            (move == Dir.STOP)):
                self.movement = move
    
        if self.adjust_coord(self.coord) == self.pos:
            self.next_move()
        
        d_x, d_y = self.adjust_coord(self.coord)
        p_x, p_y = self.pos
        adj = ((d_x > p_x) - (d_x < p_x), (d_y > p_y) - (d_y < p_y))
        adj = tuple(a * self.speed for a in adj)
        self.pos = tuple(map(sum, zip(self.pos, adj)))

    def next_move(self) -> None:
        """
        Checks whats the next coordinate player is going to
        depending on movement (arrow keys) and if walls are
        open in that direction.
        """
        pos = self.coord
        tile = self.maze[pos[0]][pos[1]]

        if self.movement == Dir.UP and not tile & 1:
            self.coord = (pos[0] - 1, pos[1])
            self.face_dir = Dir.UP
        elif self.movement == Dir.RIGHT and not tile & 2:
            self.coord = (pos[0], pos[1] + 1)
            self.face_dir = Dir.RIGHT
        elif self.movement == Dir.DOWN and not tile & 4:
            self.coord = (pos[0] + 1, pos[1])
            self.face_dir = Dir.DOWN
        elif self.movement == Dir.LEFT and not tile & 8:
            self.coord = (pos[0], pos[1] - 1)
            self.face_dir = Dir.LEFT
        elif self.movement == Dir.STOP:
            pass

    def respawn(self) -> None:
        """Resets player's position."""
        super().respawn()
        self.movement = Dir.STOP
import pyray as pr

from .entity import Status, Dir, Entity
from .path_finder import PathFinder


class Ghost(Entity):
    def __init__(self, pos: tuple[int, int], color: pr.Color) -> None:
        face = Dir.RIGHT if pos[0] == 0 else Dir.LEFT
        super().__init__(Status.CHASE, pos, face)
        self.color = color
        self.timer = 0.0

    def update(self, target: tuple[int, int], cheat_mode: bool, now: float) -> None:
        """
        Update ghost's direction, position and status.

        Parameters
        ----------
        target: tuple[int, int]
            Player's position.
        cheat_mode: bool
            If player is playing on regular or cheat mode.
        now: float
            Time since last frame.
        """
        # check in what state is the ghost
        if self.mode == Status.FRIGHT and self.timer + 8 < now:
            self.blink_mode()
        elif self.mode == Status.BLINK and self.timer + 11 < now:
            self.chase_mode()
        elif (self.mode == Status.EYES and
              self.coord == self.initial_state["coord"]):
            self.chase_mode()

        # check if ghost reached next tile
        a_x, a_y = self.adjust_coord(self.coord)
        b_x, b_y = self.pos
        if abs(a_x - b_x) < 3 and abs(a_y - b_y) < 3:
            self.pos = self.adjust_coord(self.coord)
            self.next_move(target, cheat_mode)

        # move as many pixels as self.speed
        adj = ((a_x > b_x) - (a_x < b_x), (a_y > b_y) - (a_y < b_y))
        adj = tuple(a * self.speed for a in adj)
        self.pos = tuple(map(sum, zip(self.pos, adj)))

    def next_move(self, target: tuple[int, int], cheat_mode) -> None:
        """
        Updates ghost's next position (self.coord) according to its
        current mode and player's position.

        Parameters
        ----------
        target: tuple[int, int]
            Player's current position.
        cheat_mode: bool
            If player is playing in regular or cheat mode.
        """
        if cheat_mode:
            new_coord = self.path_finder.wander(self.coord)
        elif self.mode == Status.CHASE:
            new_coord = self.path_finder.path_to_target(target)[self.coord]
        elif self.mode in [Status.FRIGHT, Status.BLINK]:
            new_coord = self.path_finder.escape_target(self.coord, target)
        elif self.mode == Status.EYES:
            new_coord = self.path_finder.back_home(
                self.coord,
                self.initial_state["coord"]
            )
        
        if self.coord[0] > new_coord[0]:
            self.face_dir = Dir.LEFT
        elif self.coord[0] < new_coord[0]:
            self.face_dir = Dir.RIGHT
        self.coord = new_coord

    def respawn(self) -> None:
        """Resets initial parameters (position / mode)."""
        super().respawn()
        self.chase_mode()

    def chase_mode(self) -> None:
        """Sets chase mode / regular speed."""
        self.mode = Status.CHASE
        self.speed = 3

    def frightened_mode(self, start: float) -> None:
        """Sets fright mode / slower speed / start timer."""
        self.mode = Status.FRIGHT
        self.timer = start
        self.speed = 2

    def blink_mode(self) -> None:
        """Sets blink mode."""
        self.mode = Status.BLINK

    def eye_mode(self) -> None:
        """Sets eye mode / faster speed."""
        self.mode = Status.EYES
        self.speed = 4


class Blinky(Ghost):
    def __init__(self, maze) -> None:
        self.path_finder = PathFinder(maze)
        pos = (0, 0)
        super().__init__(pos, pr.RED)
        

class Pinky(Ghost):
    def __init__(self, maze) -> None:
        self.path_finder = PathFinder(maze) 
        pos = (0, len(maze[0]) - 1)
        super().__init__(pos, pr.PINK)
        

class Inky(Ghost):
    def __init__(self, maze) -> None:
        self.path_finder = PathFinder(maze)
        pos = (len(maze) - 1, 0)
        super().__init__(pos, pr.SKYBLUE)
        

class Clyde(Ghost):
    def __init__(self, maze) -> None:
        self.path_finder = PathFinder(maze)
        pos = (len(maze) - 1, len(maze[0]) - 1)
        super().__init__(pos, pr.ORANGE)

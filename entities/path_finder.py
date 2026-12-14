import pyray as pr
from random import randint

from .entity import Status, Dir, Entity


class PathFinder:
    def __init__(self, maze: list[list[int]]) -> None:
        self.maze = maze

    def path_to_target(self, target: tuple[int, int]
            ) -> dict[tuple[int, int], tuple[int, int]]:
        """
        Finds all possible paths to target and stores the next move
        in a dictionary where the key is the current coordinate.

        Parameters
        ----------
        target: tuple[int, int]
            Every path's goal.
        
        Returns
        -------
        Dictionary where keys are present position and values are
        the next position in a path towards target.
        """
        queue = [target]
        came_from = {target: target}

        while queue:
            pos = queue.pop(0)
            tile = self.maze[pos[0]][pos[1]]

            neighbors = [
                ((pos[0] - 1, pos[1]), tile & 1),
                ((pos[0], pos[1] + 1), tile & 2),
                ((pos[0] + 1, pos[1]), tile & 4),
                ((pos[0], pos[1] - 1), tile & 8)
            ]

            for neighbor, wall in neighbors:
                if wall == 0 and neighbor not in came_from:
                    came_from[neighbor] = pos
                    queue.append(neighbor)
        return came_from

    def back_home(self, pos: tuple[int, int],
            home: tuple[int, int]) -> tuple[int, int]:
        """Given a path from pos to home, gives the next move."""
        came_from = self.path_to_target(home)
        return came_from[pos]

    def escape_target(self, pos: tuple[int, int],
            target: tuple[int, int]) -> tuple[int, int]:
        """
        Provides the next move in a path randomly generated to the
        opposite quadrant in the maze from where is target.

        Parameters
        ----------
        pos: tuple[int, int]
            Current entity's position.
        target: tuple[int, int]
            Target's position.

        Returns
        -------
        Coordinates to the next move.
        """
        width, height = len(self.maze[0]) - 1, len(self.maze) - 1
        p_x, p_y = target

        d_x = randint(0, width // 2) if p_x > width // 2 else randint(width // 2, width)
        d_y = randint(0, height // 2) if p_x > height // 2 else randint(height // 2, height)
        
        return (self.path_to_target((d_y, d_x)))[pos]


    def wander(self, pos: tuple[int, int]) -> tuple[int, int]:
        """Provides a possible random next move."""
        tile = self.maze[pos[0]][pos[1]]
        neighbors = [
            ((pos[0] - 1, pos[1]), tile & 1),
            ((pos[0], pos[1] + 1), tile & 2),
            ((pos[0] + 1, pos[1]), tile & 4),
            ((pos[0], pos[1] - 1), tile & 8)
        ]
        valid_neighbors = [n for n in neighbors if n[1] == 0]
        return valid_neighbors[randint(0, len(valid_neighbors) - 1)][0]

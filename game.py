from dataclasses import dataclass, field
import pyray as pr
from random import randint

from mazegenerator.mazegenerator import MazeGenerator
from parser import Level
from visual import Visual
from entities.entity import Entity, Status
from entities.player import Player
from entities.ghost import Ghost, Blinky, Pinky, Inky, Clyde, PathFinder

# from entity import Entity, Status
# from player import Player
# from ghost import Ghost, Blinky, Pinky, Inky, Clyde, PathFinder
from visu.window import Window
from visu.title_bar import TitleBar



@dataclass
class Game:
    # settings
    __lives: int
    __pacgum: int
    __points_per_pacgum: int
    __points_per_super_pacgum: int
    __points_per_ghost: int
    __level_max_time: int
    visual: Visual
    cheat_mode: bool = False
    corr = 48

    # game status
    time_left: float = 0.0
    pacgums_left: int = 0
    lives_left: int = 0
    level: int = 0
    score: int = 0
    pause: bool = False
    gameover: bool = False

    # current level's elements
    maze: list[list[int]] = None
    pacgum_map: list[list[int]] = None
    player: Player = None
    ghosts: list[Ghost] = None

    window: Window | None = field(default=None, repr=False)
    title_bar: TitleBar | None = field(default=None, repr=False)

    def play(self, level_config: Level, cheat_mode: bool) -> int:
        """
        Loop that controls one level of the game.

        Parameters
        ----------
        level_config: Level
            Object containing current level's settings.
        """
        self.setup_game(level_config, cheat_mode)
        self.gameover = False
        gameover_status = 0
        move = None

        title_bar = self.window.title_bar
        close_dialog = self.window.close_dialog
        palette = self.window.palette

        while not pr.window_should_close():
            end = 0

            if self._handle_exit(title_bar, close_dialog):
                break
            if pr.is_key_pressed(pr.KEY_ESCAPE):
                return 0

            close_box_open = close_dialog is not None and close_dialog.visible
            if not close_box_open:
                if pr.is_key_pressed(pr.KEY_SPACE):
                    self.pause = not self.pause
                move = pr.get_key_pressed()

    # VISUALISATION
            pr.begin_drawing()
            pr.clear_background(palette.darkblue)

            self.visual.display_game(
                pacgums=self.pacgum_map,
                player=(*self.player.pos, self.player.face_dir),
                ghosts=self.ghosts_state(),
            )

            self._display_data(self.window.fonts)

            # managing end and endscreen
            if not self.gameover:
                end = self.update_game(move)
                if end:
                    self.gameover = True
                    gameover_status = end

            # gameover and pause screens displaying
            if self.gameover:
                self.visual.gameover_screen(
                    self.window, self.score, gameover_status)
            elif self.pause:
                self.visual.pause_screen()

            self._draw_window_components()

            pr.end_drawing()
            # if end:
            #     return end # On gere `if end: return end` apres `end = self.update_game(move)` ci-dessus.
            if self.gameover:
                if (pr.is_key_pressed(pr.KEY_ENTER)
                        or pr.is_key_pressed(pr.KEY_KP_ENTER)):
                    return gameover_status

    def _handle_exit(self, title_bar, close_dialog) -> bool:
        if title_bar is not None:
            close_button = title_bar.handle_events()
            clicked_close = (
                close_dialog is not None
                and not close_dialog.visible
                and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT)
                and pr.check_collision_point_rec(
                    pr.get_mouse_position(), close_button))
            if clicked_close:
                self.pause = True
                close_dialog.show()
        close_box_open = close_dialog is not None and close_dialog.visible
        if close_box_open and close_dialog.yes():
            return True
        if close_box_open and not close_dialog.visible:
            self.pause = False
        return False

    def _display_data(self, fonts) -> None:
            self.visual.display_level(fonts, self.level)
            self.visual.display_score(fonts, self.score)
            self.visual.display_time(fonts, int(self.time_left))
            if not self.cheat_mode:
                self.visual.display_lives(self.lives_left)

    def _draw_window_components(self) -> None:
        title_bar = self.window.title_bar
        close_dialog = self.window.close_dialog
        fonts = self.window.fonts
        palette = self.window.palette

        if title_bar is not None and fonts is not None:
            title_bar.draw(fonts, palette)
        if close_dialog is not None:
            close_dialog.build()


    def setup_game(self, level_config: Level, cheat_mode: bool) -> None:
        """
        Initial game setup (instanciate entities, generates
        maze, set timer).
        
        Parameters
        ----------
        level_config: Level
            Object containing level's width, height and seed.
        """
        self.lives_left = self.__lives
        self.pacgums_left = self.__pacgum
        self.cheat_mode = cheat_mode
        self.create_maze(level_config)
        self.visual.setup_win(
            self.maze,
            self.window.title_bar_height
            if self.window.title_bar is not None else 0)
        self.create_pacgums()
        self.player = Player(self.maze)
        self.ghosts = [
            Blinky(self.maze),
            Pinky(self.maze),
            Inky(self.maze),
            Clyde(self.maze),
        ]
        self.time_left = float(self.__level_max_time)
        self.pause = False

    def update_game(self, move: int) -> int:
        """
        Updates game state (position of entities, state of
        pacgums, check for collisions).

        Parameters
        ----------
        move: int
            Movement made by player (key number).
        """
        if not self.pause:
            self.time_left -= pr.get_frame_time()
            now = pr.get_time()
            for ghost in self.ghosts:
                ghost.update(self.player.coord, self.cheat_mode, now)
            self.player.update(move)

            if ((self.collision_detection() or self.time_left <= 0.0)
                    and not self.cheat_mode):
                if not self.respawn():
                    return 3
            if self.pacgums_left == 0:
                self.level += 1
                return 2 if self.cheat_mode else 1
        return 0

    #------------------- ENTITIES -------------------
    def collision_detection(self) -> bool:
        """
        Check if ghosts and player collided or if player ate
        pacgums and updates game status accordingly.
        """
        for ghost in self.ghosts:
            if self.player.collision(ghost.pos, self.corr // 5):
                if ghost.mode == Status.CHASE and not self.cheat_mode:
                    return True
                elif ghost.mode in [Status.FRIGHT, Status.BLINK]:
                    self.score += self.__points_per_ghost
                    ghost.eye_mode()

        x, y = self.player.coord  # closest gum's coordinates
        gum_value = self.pacgum_map[x][y]  # if it's 0, 1 or 2
        gum_pos = self.player.adjust_coord((x, y))

        if (gum_value and self.player.collision(gum_pos, self.corr // 25)):
            if gum_value == 1:
                self.score += self.__points_per_pacgum
            elif gum_value == 2:
                self.score += self.__points_per_super_pacgum
                start = pr.get_time()
                for ghost in self.ghosts:
                    ghost.frightened_mode(start)
            self.pacgums_left -= 1
            self.pacgum_map[x][y] = 0

    def respawn(self) -> bool:
        """Resets ghosts and player's initial states."""
        pr.wait_time(0.5)
        self.time_left = self.__level_max_time
        self.lives_left -= 1
        if self.lives_left <= 0:
            return False
        
        for ghost in self.ghosts:
            ghost.respawn()
        self.player.respawn()
        return True

    def ghosts_state(self) -> list[tuple[int]]:
        return [(*g.pos, g.face_dir, g.color, g.mode) for g in self.ghosts]

    #------------------- MAZE -------------------
    def create_maze(self, level: Level) -> None:
        """
        Generates new maze with mazegenerator package.
        
        Parameters
        ----------
        level: Level
            Object containing maze settings.
        """
        self.maze = MazeGenerator(
            size=(level.width, level.height), perfect=False,
            seed=level.seed).maze

    #------------------- PACGUMS -------------------
    def create_pacgums(self) -> None:
        """Places all pacgums in maze."""
        width = len(self.maze[0])
        height = len(self.maze)
        corners = [(0, 0), (0, width - 1), (height - 1, 0),     
            (height - 1, width - 1)]

        # calculates how many pacgums fit in the maze
        gum_map = [[0 for col in range(width)] for row in range(height)]
        gums = min([self.pacgums_left, self.max_gum_count()])
        self.pacgums_left = gums
        
        for row, col in corners:  # add super pacgums
            if gums:
                gum_map[row][col] = 2
                gums -= 1

        while gums:  # add regular pacgums
            row, col = randint(0, height - 1), randint(0, width - 1)
            if gum_map[row][col] == 0 and self.maze[row][col] != 15:
                gum_map[row][col] = 1
                gums -= 1

        self.pacgum_map = gum_map

    def max_gum_count(self) -> int:
        """Calculates the maximum amount of gums that fit."""
        return sum([sum([1 for t in line if t != 15])
            for line in self.maze])

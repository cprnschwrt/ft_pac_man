import os
import pyray as pr
from pathlib import Path

# from entity import Status
from entities.entity import Status, Dir
from visu.menu import Instructions
from visu.styles import Palette
from visu.window import Window


def _rgba(colour) -> tuple[int, int, int, int]:
    if hasattr(colour, "r"):
        return colour.r, colour.g, colour.b, colour.a
    r, g, b, *a = colour
    return r, g, b, (a[0] if a else 255)


class Visual:
    def __init__(self, corr: int, window: Window) -> None:
        self.window = window
        self.fonts = window.fonts
        self.colour = window.palette
        self.instructions = Instructions(self.fonts, self.colour)

        self.maze = None
        self.tiles = []
        self.player_idx = 0
        self.player = []
        self.ghost_idx = 0
        self.ghost = []
        self.fright = []
        self.blink = []
        self.eyes = None
        self.scale = 2
        self.corr = corr * self.scale

        self.ghost_cache: dict[tuple, list[pr.Texture2D]] = {}
        self.view_scale = 1.0
        self.view_x = 0.0
        self.view_y = 0.0
        self.hp_texture = None

    def load_textures(self) -> None:
        for i in range(16):
            self.tiles.append(pr.load_image(f"assets/tiles/tile_{i}.png"))
        self.player = self._gif_maker("assets/sprites/pacman")
        self.ghost = self._gif_maker("assets/sprites/ghost")
        self.fright = self._gif_maker("assets/sprites/fright")
        self.blink = self._gif_maker("assets/sprites/blink2")
        self.eyes = pr.load_texture("assets/sprites/eyes.png")
        self.hp_texture = pr.load_texture("assets/sprites/hp.png")

    def setup_win(self, maze, top_offset: int = 0) -> None:
        self.maze_texture(maze)
        # width = int(len(maze[0]) * self.corr)
        # height = int(len(maze) * self.corr)
        # pr.set_window_size(width, height)
        self.setup_view(top_offset)

    def setup_view(self, top_offset: int = 0) -> None:
        screen_width = pr.get_screen_width()
        screen_height = pr.get_screen_height() - top_offset
        game_width = self.maze.width
        game_height = self.maze.height

        self.view_scale = min(
            screen_width / game_width, screen_height / game_height)
        self.view_x = (screen_width - game_width * self.view_scale) / 2
        self.view_y = (
            top_offset * 1.9
            + screen_height - game_height * self.view_scale) / 2

    def get_game_rect(self) -> pr.Rectangle:
        return pr.Rectangle(
            self.view_x, self.view_y,
            self.maze.width * self.view_scale,
            self.maze.height * self.view_scale)

    def _gif_maker(self, sprites: str | Path, colour=None,
                  pattern: str = "*.png") -> list[pr.Texture2D]:
        rgb = _rgba(colour)[:3] if colour is not None else None
        gif = []
        for path in sorted(Path(sprites).glob(pattern)):
            frame = pr.load_image(str(path))
            if rgb is not None:
                self._recolour(frame, rgb)
            gif.append(pr.load_texture_from_image(frame))
            pr.unload_image(frame)
        return gif

    def maze_texture(self, maze: list[list[int]]) -> None:
        if self.maze is not None:
            pr.unload_texture(self.maze)

        tile_w, tile_h = self.tiles[0].width, self.tiles[0].height
        maze_img = pr.gen_image_color(
            int(len(maze[0]) * self.corr),
            int(len(maze) * self.corr),
            pr.BLANK
        )

        for y, line in enumerate(maze):
            for x, tile in enumerate(line):
                pr.image_draw(
                    maze_img,
                    self.tiles[tile],
                    pr.Rectangle(0, 0, tile_w, tile_h),
                    pr.Rectangle(x * self.corr, y * self.corr,
                                 self.corr, self.corr),
                    pr.WHITE
                )

        self.maze = pr.load_texture_from_image(maze_img)
        pr.unload_image(maze_img)


    def update_mouse(self, surface: pr.Rectangle) -> None:
        '''Mouse pointer invisibilisation'''
        mouse = pr.get_mouse_position()
        if pr.check_collision_point_rec(mouse, surface):
            pr.hide_cursor()
        else:
            pr.show_cursor()


    def display_game(self, pacgums, player, ghosts) -> None:
        # Mouse invisibilisation
        self.update_mouse(self.get_game_rect())

        # pr.draw_texture(self.maze, 0, 0, pr.WHITE)
        pr.draw_texture_pro(
            self.maze, pr.Rectangle(0, 0, self.maze.width, self.maze.height),
            self.get_game_rect(), pr.Vector2(0, 0), 0, pr.WHITE)
        self.display_pacgums(pacgums)

        self.draw_pacman(*player)
        for g in ghosts:
            self.draw_ghost(*g)
            # self.draw_entity(*g)
        # self.draw_entity(player[0], player[1], Status.ALIVE)

    def draw_pacman(self, x: int, y: int, face_dir) -> None:
        # sc = (self.corr * 1.4) / self.player[0].width
        # x = (self.scale * x) + (self.corr * 0.17)
        # y = (self.scale * y) + (self.corr * 0.17)
        # pos = self.sprite_center(x, y, self.player[0].width, sc)
        sc = (self.corr * .7 / self.player[0].width) * self.view_scale
        pos = pr.Vector2(
            self.view_x + self.scale * x * self.view_scale,
            self.view_y + self.scale * y * self.view_scale)
        size = self.player[0].width * sc
        offset = (self.corr * self.view_scale - size) / 2
        pos.x += offset
        pos.y += offset

        match face_dir:
            case Dir.RIGHT:
                rot = 0
            case Dir.DOWN:
                # rot, x = 90, x + (self.scale * 30)
                # rot, pos.x = 90, pos.x + self.sprite_offset(self.scale * 30)
                rot = 90
                pos.x += size
                # pos.x += self.scale * 30 * self.view_scale
            case Dir.LEFT:
                # rot, x, y = 180, x + (self.scale * 30), y + (self.scale * 30)
                rot = 180
                pos.x += size
                pos.y += size
                # pos.x += self.scale * 30 * self.view_scale
                # pos.y += self.scale * 30 * self.view_scale
            case Dir.UP:
                # rot, y = 270, y + (self.scale * 30)
                rot = 270
                pos.y += size
                # pos.y += self.scale * 30 * self.view_scale

        pr.draw_texture_ex(
            self.player[self.player_idx],
            pos, # pr.Vector2(int(x), int(y)),
            rot, sc, pr.WHITE)

        if self.player_idx < len(self.player) - 1:
            self.player_idx += 1
        else:
            self.player_idx = 0

    # ------------------- GHOSTS -------------------
    def draw_ghost(
            self, x: int, y: int, face_dir=Dir.RIGHT,
            colour=pr.RED, mode=Status.CHASE
    ) -> None:
        # sc = self.sprite_scale(self.corr * 0.4, self.ghost[0].width)
        # # x = int((self.scale * x) + (self.corr * 0.15))
        # # y = int((self.scale * y) + (self.corr * 0.15))
        # pos = self.sprite_center(x, y, self.ghost[0].width, sc)
        sc = (self.corr * .4 / self.ghost[0].width) * self.view_scale
        pos = pr.Vector2(
            self.view_x + self.scale * x * self.view_scale,
            self.view_y + self.scale * y * self.view_scale)
        t = int(pr.get_time() * 10)
        size = self.ghost[0].width * sc
        offset = (self.corr * self.view_scale - size) / 2
        pos.x += offset
        pos.y += offset
        match mode:
            case Status.CHASE:
                match face_dir:
                    case Dir.RIGHT:
                        rot = 0
                    case Dir.LEFT:
                        rot = 180
                        # rot, x, y = 180, x + (self.scale * 30), y + (self.scale * 30)
                        pos.x += sc * self.ghost[0].width
                        pos.y += sc * self.ghost[0].width
                    # case _:
                    #     rot = 0 #
                pr.draw_texture_ex(
                    self._ghost_frames(colour)[t % len(self.ghost)],
                    pos,  # pr.Vector2(x, y),
                    rot, sc, pr.WHITE)

            case Status.FRIGHT:
                pr.draw_texture_ex(
                    self.fright[t % len(self.fright)],
                    pos,  # pr.Vector2(x, y),
                    0, sc, pr.WHITE)

            case Status.BLINK:
                pr.draw_texture_ex(
                    self.blink[t % len(self.blink)],
                    pos,  # pr.Vector2(x, y),
                    0, sc, pr.WHITE)

            case Status.EYES:
                pr.draw_texture_ex(
                    self.eyes,
                    pos,  # pr.Vector2(x, y),
                    0, sc, pr.WHITE)

    def _recolour(self, img: pr.Image, rgb: tuple[int, int, int]) -> None:
        pr.image_color_replace(
            img,
            pr.Color(255, 0, 0, 255), pr.Color(rgb[0], rgb[1], rgb[2], 255))

    def _ghost_frames(self, colour) -> list[pr.Texture2D]:
        key = _rgba(colour)
        if key not in self.ghost_cache:
            self.ghost_cache[key] = self._gif_maker("assets/sprites/ghost", key)
        return self.ghost_cache[key]

    # ------------------- PACGUMS ------------------- 
    def display_pacgums(self, pacgums) -> None:
        p_size = self.corr // 20
        sp_size = self.corr // 10

        for row, line in enumerate(pacgums):
            for col, tile in enumerate(line):
                if tile:
                    # pos = self.tile_to_screen(col, row)
                    x = self.corr * col + self.corr / 2
                    y = self.corr * row + self.corr / 2
                    pos = pr.Vector2(
                        self.view_x + x * self.view_scale,
                        self.view_y + y * self.view_scale)
                    rad = sp_size if tile == 2 else p_size
                    pr.draw_circle(
                        int(pos.x), int(pos.y),
                        rad * self.view_scale,  # self.game_size_to_screen(rad),
                        pr.WHITE)

    # ------------------- DATA -------------------
    # Displays level, score, time and lives.
    def _draw_data(
        self, font, text: str, x: float, y: float, font_size: float
    ) -> None:
        pr.draw_text_ex(
            font.pixel, text, pr.Vector2(x, y), font_size, 0, pr.WHITE)

    def display_level(self, font, level_number: int) -> None:
        rect = self.get_game_rect()
        self._draw_data(
            font, f"LEVEL {level_number}",
            rect.x + rect.width + 20, rect.y + 15, 30)

    def display_score(self, font, score: int) -> None:
        rect = self.get_game_rect()
        self._draw_data(
            font, f"SCORE : {score}",
            rect.x + rect.width + 20, rect.y + 60, 20)

    def _format_time(self, time_left: int) -> str:
        min, sec = divmod(int(time_left), 60)
        return f"{min:02d}:{sec:02d}"

    def display_time(self, font, time_left: int) -> None:
        rect = self.get_game_rect()
        self._draw_data(
            font, f"TIME : {self._format_time(time_left)}",
            rect.x + rect.width + 20, rect.y + 90, 20)

    def display_lives(self, lives: int) -> None:
        rect = self.get_game_rect()
        size = 42
        gap = 5
        x = rect.x + rect.width + 20
        y = rect.y + 112

        texture_scale = size / self.hp_texture.width
        for index in range(lives):
            pr.draw_texture_ex(
                self.hp_texture, pr.Vector2(x + index * (size + gap), y), 0,
                texture_scale, pr.WHITE)

    # ------------------- SCREENS -------------------
    def pause_screen(self, window=None) -> None:
        rect = window.get_rect() if window else pr.Rectangle(
            0, 0, pr.get_screen_width(), pr.get_screen_height())

        if self.instructions is not None:
            self.instructions.show()
            self.instructions.show_exit_msg = False
            self.instructions.build()
            self.instructions.show_exit_msg = True
        font = self.fonts.pixel

        text = "PAUSE"
        font_size = 99
        size = pr.measure_text_ex(font, text, font_size, 0)
        x = rect.x + (rect.width - size.x) / 2
        y = rect.y + (rect.height - size.y) / 2 - 420
        pr.draw_text_ex(
            font, text, pr.Vector2(x, y), font_size, 0, pr.WHITE)

    def gameover_screen(
            self, window=None, score: int = 0, status: int = 3) -> None:
        c = self.colour
        rect = window.get_rect() if window else pr.Rectangle(
            0, 0, pr.get_screen_width(), pr.get_screen_height())

        pr.draw_rectangle(
            0, 0, pr.get_screen_width(), pr.get_screen_height(),
            c.alphagrey)
        font = self.fonts.pixel

        text = "VICTORY !" if status in [1, 2] else "GAME OVER !"
        font_size = 99
        size = pr.measure_text_ex(font, text, font_size, 0)
        x = rect.x + (rect.width - size.x) / 2
        y = rect.y + (rect.height - size.y) / 2
        pr.draw_text_ex(
            font, text, pr.Vector2(x, y), font_size, 0, pr.WHITE)

        score_text = f"SCORE : {score}"
        score_size = pr.measure_text_ex(font, score_text, font_size, 0)
        score_x = rect.x + (rect.width - score_size.x) / 2
        score_y = y + size.y + 50
        pr.draw_text_ex(
            font, score_text, pr.Vector2(score_x, score_y), font_size, 0,
            pr.WHITE)

    # ------------------- CLEANUP -------------------
    def cleanup(self) -> None:
        if self.maze is not None:
            pr.unload_texture(self.maze)
            self.maze = None

        for texture in self.tiles:
            pr.unload_image(texture)
        self.tiles.clear()

        for texture in self.player:
            pr.unload_texture(texture)
        self.player.clear()

        for texture in self.ghost:
            pr.unload_texture(texture)
        self.ghost.clear()

        for texture in self.fright:
            pr.unload_texture(texture)
        self.fright.clear()

        for texture in self.blink:
            pr.unload_texture(texture)
        self.blink.clear()

        for texture in self.ghost_cache.values():
            for frame in texture:
                pr.unload_texture(frame)
        self.ghost_cache.clear()

        if self.eyes is not None:
            pr.unload_texture(self.eyes)
            self.eyes = None

        if self.hp_texture is not None:
            pr.unload_texture(self.hp_texture)
            self.hp_texture = None

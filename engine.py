import os
import json
from pydantic import BaseModel
import pyray as pr

from visu.menu import Button, CheatBtn, Highscores, Menu, MainMenu, CheatMenu, FinalMenu, Instructions, get_highscores, update_highscores
from parser import Config, Level
from game import Game
# from visu.menu import MainMenu
from visual import Visual
from visu.styles import Fonts, Palette, cleanup_fonts
from visu.title_bar import TitleBar
from visu.dialogs import CloseDialog
from visu.window import Window


class Highscores(BaseModel):
    highscores: dict[str, int]


class Pacman:
    def __init__(self, config: Config, window: Window) -> None:
        self.config = config
        self.window = window #

        self.highscore_filename: str = config.highscore_filename # nota : revoir version get_highscore
        self.highscore: Highscores = get_highscores(config.highscore_filename) #
        # self.menu = Menu(config.highscore_filename)

        self.visual = Visual(48, window) #
        self.visual.load_textures()

        self.game = Game(
            self.config.lives,
            self.config.pacgum,
            self.config.points_per_pacgum,
            self.config.points_per_super_pacgum,
            self.config.points_per_ghost,
            self.config.level_max_time,
            self.visual,
            window=window #
        )

        self.main_menu = MainMenu(self.highscore, window.fonts, window.palette)
        self.cheat_menu = CheatMenu(window.fonts, window.palette)
        self.final_menu = FinalMenu(window.fonts, window.palette)
        self.instructions = Instructions(window.fonts, window.palette)

        self.cheat: CheatBtn | None = None

    def launch(self) -> None:
        status = 0

        self.main_menu.show()
        while not pr.window_should_close():
            quitting, close_box = self._closing()
            if quitting:
                break

            # est deplace dans `elif status in [1, 2]`
            # checks if player already passed all levels
            # if len(self.config.levels) == self.game.level:
            #     status = 3

            # gets into main menu
            if status == 0 and not close_box:
                status = self._main_or_cheat_menu() #

                # clears level and score
                if status in [1, 2]:
                    self._reset_game() #

            # starts playing the game
            elif status in [1, 2]:
                status = self.game.play(
                    self.config.levels[self.game.level],
                    True if status == 2 else False)

                # checks if player already passed all levels
                if status != 3 and self.game.level == len(self.config.levels): #
                    status = 3
                self._show_menu_according_to(status) #

            # goes to final menu (name input)
            elif status == 3 and not close_box:
                status = self._final_draw_up(self.game.score)

            # leaves the game
            elif status == 4:
                _ = pr.get_key_pressed()
                break

            # shows info
            elif status == 5 and not close_box:
                status = self._instructions_draw_up() # a voir encore ce qu'on met dedans

            self._draw(status)
        self.cleanup() #
        pr.close_window()

    # -- clears game parameters --
    def _reset_game(self) -> None:
        self.game.level = 0
        self.game.score = 0

    # -- handles closing --
    def _closing(self) -> tuple[bool, bool]:
        initially_visible = (
            self.window.close_dialog is not None
            and self.window.close_dialog.visible)
        if self.window.title_bar is not None:
            close_btn = self.window.title_bar.handle_events()
            if (self.window.close_dialog is not None
                and not self.window.close_dialog.visible
                and pr.is_mouse_button_pressed(pr.MOUSE_BUTTON_LEFT)
                and pr.check_collision_point_rec(
                    pr.get_mouse_position(), close_btn)):
                self.window.close_dialog.show()
        if (self.window.close_dialog is not None
                and self.window.close_dialog.yes()):
            return True, True
        return False, initially_visible

    # -- handles menus --
    def _main_or_cheat_menu(self) -> int:
        if self.cheat_menu.visible:
            return self._cheat_draw_up()
        return self._main_draw_up()

    def _main_draw_up(self) -> int:
        if pr.is_key_pressed(pr.KEY_ESCAPE):
            return 4

        result = self.main_menu.enter()
        if result == Button.START:
            self.cheat = None
            return 1

        if result == Button.CHEAT:
            self.main_menu.hide()
            self.cheat_menu.show()
            return 0
        if result == Button.INSTR:
            self.main_menu.hide()
            self.instructions.show()

        elif result == Button.ESC and self.window.close_dialog:
            self.window.close_dialog.show()
            return 0
        return int(result)

    def _cheat_draw_up(self) -> int:
        result = self.cheat_menu.enter()
        if result == CheatBtn.RETURN:
            self.cheat_menu.hide()
            self.main_menu.show()

        if result in [CheatBtn.IMMORTAL, CheatBtn.SPEED, CheatBtn.FREEZE]:
            self.cheat = result
            self.cheat_menu.hide()
            return 1
        return 0

    def _final_draw_up(self, score: int) -> int:
        name = self.final_menu.enter()
        if name is None:
            return 3
        accepted = update_highscores(
            self.highscore_filename, name, score, self.highscore.highscores)
        if accepted:
            self._reset_game()
            self.final_menu.hide()
            self.main_menu.show()
            return 0
        self.final_menu.name = ""
        self.final_menu.message = "Already used."
        return 3

    def _instructions_draw_up(self) -> int:
        if self.instructions.enter() is not None:
            self.instructions.hide()
            self.main_menu.show()
            return 0
        return 5

    def _draw(self, status: int) -> None:
        pr.begin_drawing()
        pr.clear_background(self.window.palette.darkblue)

        if self.window.title_bar is not None:
            self.window.title_bar.draw(
                self.window.fonts, self.window.palette)

        # current menu
        if status == 0:
            menu = self.cheat_menu if self.cheat_menu.visible else self.main_menu
        elif status == 3:
            menu = self.final_menu
        elif status == 5:
            menu = self.instructions
        else:
            menu = None

        if menu is not None:
            menu.build()

        # mouse update
        if (self.window.close_dialog is None
                or not self.window.close_dialog.visible):
            if menu is not None:
                surface = self.window.get_rect(menu)
                self.visual.update_mouse(surface)

        # closing
        if self.window.close_dialog is not None:
            self.window.close_dialog.build()

        pr.end_drawing()

    def _show_menu_according_to(self, status) -> None:
        if status == 0:
            self.main_menu.show()
        elif status == 3:
            self.final_menu.show()

    # -- cleanups --
    def cleanup(self) -> None:
        self.visual.cleanup()
        self.main_menu.cleanup()
        self.final_menu.cleanup()
        cleanup_fonts(self.window.fonts)

# # doublon -> menu.py
#     def get_highscores(self, file_name) -> Highscores:
#         try:
#             with open(file_name, 'r') as f:
#                 return Highscores.model_validate_json(f.read())
#         except Exception:
#             return Highscores(highscores={})

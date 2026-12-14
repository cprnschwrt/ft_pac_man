from abc import ABC, abstractmethod
from typing import Literal
import pyray as p

from .styles import Palette
from .window import Window


class Dialog(ABC):
    def __init__(self, width: int, height: int, window: Window) -> None:
        self.width = width
        self.height = height
        self.window = window
        self.visible = False

    def show(self) -> None:
        self.visible = True
        p.hide_cursor()

    def hide(self) -> None:
        self.visible = False
        p.show_cursor()

    def draw_background(self, colour: Palette) -> None:
        p.draw_rectangle(
            0, 0, p.get_screen_width(), p.get_screen_height(),
            colour.alphagrey)

    @abstractmethod
    def yes(self) -> bool:
        """Ask the user."""
        ...

    @abstractmethod
    def build(self, font: p.Font, btn: p.Font, colour: Palette) -> None:
        """Draw the dialog box."""
        ...


class CloseDialog(Dialog):
    def __init__(self, window: Window):
        super().__init__(500, 200, window)
        self.selected: Literal[0, 1] = 1

    def show(self) -> None:
        self.visible = True
        self.selected = 1

    def yes(self) -> bool:
        if not self.visible:
            return False

        rect = self.window.get_rect(self)
        yes_btn = p.Rectangle(rect.x + 100, rect.y + 140, 120, 45)
        no_btn = p.Rectangle(rect.x + 280, rect.y + 140, 120, 45)

        if (p.is_key_pressed(p.KEY_LEFT) or p.is_key_pressed(p.KEY_RIGHT)
                or p.is_key_pressed(p.KEY_UP) or p.is_key_pressed(p.KEY_DOWN)
                or p.is_key_pressed(p.KEY_TAB)):
            self.selected ^= 1
        if p.is_key_pressed(p.KEY_ENTER) or p.is_key_pressed(p.KEY_KP_ENTER):
            if self.selected == 0:
                return True
            if self.selected == 1:
                self.hide()
                return False

        if p.is_mouse_button_pressed(p.MOUSE_BUTTON_LEFT):
            mouse = p.get_mouse_position()
            if p.check_collision_point_rec(mouse, no_btn):
                self.hide()
                return False
            return p.check_collision_point_rec(mouse, yes_btn)
        return False

    def build(self) -> None:
        if not self.visible:
            return

        px = self.window.fonts.pixel
        c = self.window.palette
        rect = self.window.get_rect(self)
        mouse = p.get_mouse_position()
        yes_btn = p.Rectangle(rect.x + 100, rect.y + 140, 120, 45)
        no_btn = p.Rectangle(rect.x + 280, rect.y + 140, 120, 45)

        p.draw_rectangle(
            0, 0, p.get_screen_width(), p.get_screen_height(), c.alphagrey)
        p.draw_rectangle(
            int(rect.x), int(rect.y), self.width, self.height, c.darkgrey)
        p.draw_rectangle_lines(
            int(rect.x), int(rect.y), self.width, self.height, p.WHITE)
        p.draw_text_ex(
            self.window.fonts.sans,
            "Voulez-vous vraiment quitter `ft_pac_man` ?",
            p.Vector2(rect.x + 70, rect.y + 45), 24, 0, p.WHITE)

        if self.selected == 0 or p.check_collision_point_rec(mouse, yes_btn):
            p.draw_rectangle_rec(yes_btn, c.green)
        else:
            p.draw_rectangle_rec(yes_btn, c.grey)
        p.draw_text_ex(
            px, "OUI", p.Vector2(yes_btn.x + 32, yes_btn.y + 14), 20, 0,
            p.WHITE)

        if self.selected == 1 or p.check_collision_point_rec(mouse, no_btn):
            p.draw_rectangle_rec(no_btn, c.red)
        else:
            p.draw_rectangle_rec(no_btn, c.grey)
        p.draw_text_ex(
            px, "NON", p.Vector2(no_btn.x + 32, no_btn.y + 14), 20, 0, p.WHITE)

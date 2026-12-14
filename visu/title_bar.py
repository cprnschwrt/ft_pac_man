from dataclasses import dataclass
from pathlib import Path
import pyray as p

from .styles import Palette
from .window import Window


@dataclass
class TitleBar:
    window: object
    dragging = False
    drag_offset_x = 0
    drag_offset_y = 0
    drag_window_x = 0
    drag_window_y = 0

    def __post_init__(self) -> None:
        icon = p.load_image(
            str(Path(__file__).resolve().parent.parent / "assets/icon/pm.png"))
        p.set_window_icon(icon)
        p.image_resize(icon, 32, 32)
        self.icon_texture = p.load_texture_from_image(icon)
        p.unload_image(icon)

    def handle_events(self) -> p.Rectangle:
        width = p.get_screen_width()
        mouse = p.get_mouse_position()
        title_bar = p.Rectangle(0, 0, width - 80, self.window.title_bar_height)
        min_btn = p.Rectangle(width - 80, 0, 40, self.window.title_bar_height)
        close_btn = p.Rectangle(width - 40, 0, 40, self.window.title_bar_height)

        if (p.is_mouse_button_pressed(p.MOUSE_BUTTON_LEFT)
                and p.check_collision_point_rec(mouse, title_bar)):
            self.dragging = True
            pos = p.get_window_position()
            self.drag_window_x = int(pos.x)
            self.drag_window_y = int(pos.y)
            self.drag_offset_x = int(mouse.x)
            self.drag_offset_y = int(mouse.y)

        if self.dragging:
            if p.is_mouse_button_down(p.MOUSE_BUTTON_LEFT):
                mouse = p.get_mouse_position()
                new_x = (
                    self.drag_window_x + int(mouse.x) - self.drag_offset_x)
                new_y = (
                    self.drag_window_y + int(mouse.y) - self.drag_offset_y)
                p.set_window_position(new_x, new_y)
            else:
                self.dragging = False

        if (p.is_mouse_button_pressed(p.MOUSE_BUTTON_LEFT)
                and p.check_collision_point_rec(mouse, min_btn)):
            p.minimize_window()

        return close_btn

    def draw(self, font, colour: Palette) -> None:
        c = colour
        width = p.get_screen_width()
        mouse = p.get_mouse_position()

        p.draw_rectangle(0, 0, width, self.window.title_bar_height, c.darkgrey)
        p.draw_texture(self.icon_texture, 10, 5, p.WHITE)
        p.draw_text_ex(
            font.pixel, "ft_pac_man", p.Vector2(45, 10), 20, 0, p.WHITE)

        min_button = p.Rectangle(width - 80, 0, 40, self.window.title_bar_height)
        close_button = p.Rectangle(width - 40, 0, 40, self.window.title_bar_height)
        self.draw_button(min_button, mouse, "min", c)
        self.draw_button(close_button, mouse, "close", c, hover_colour=c.red)

    def draw_button(
            self, rect: p.Rectangle, mouse: p.Vector2, type: str,
            colour: Palette, hover_colour: p.Color = None) -> bool:
        c = colour
        if hover_colour is None:
            hover_colour = c.grey
        hovered = p.check_collision_point_rec(mouse, rect)
        if hovered:
            p.draw_rectangle_rec(rect, hover_colour)
        else:
            p.draw_rectangle_rec(rect, c.darkgrey)

        x = int(rect.x + rect.width / 2)
        y = int(rect.y + rect.height / 2)
        if type == "min":
            p.draw_line(x - 7, y + 7, x + 7, y + 7, p.WHITE)
        elif type == "close":
            p.draw_line(x - 7, y - 7, x + 7, y + 7, p.WHITE)
            p.draw_line(x + 7, y - 7, x - 7, y + 7, p.WHITE)

        return hovered

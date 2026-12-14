from dataclasses import dataclass
from typing import Any
import pyray as p


@dataclass
class Window:
    title: str
    title_bar: Any = None
    close_dialog: Any = None
    fonts: Any = None
    palette: Any = None

    screen = p.get_current_monitor()
    width = p.get_monitor_width(screen)
    height = p.get_monitor_height(screen)
    base_x = 0
    base_y = 0
    is_max = False
    title_bar_height = 40

    def __post_init__(self):
        p.set_config_flags(p.FLAG_WINDOW_UNDECORATED)
        p.init_window(self.width, self.height, self.title)
        p.set_exit_key(p.KEY_NULL)
        p.set_target_fps(60)
        p.set_window_position(self.base_x, self.base_y)

    def should_close(self) -> bool:
        return p.window_should_close()

    def get_rect(self, component=None) -> p.Rectangle:
        screen_width = p.get_screen_width()
        screen_height = p.get_screen_height()
        target = component if component is not None else self

        x = (screen_width - target.width) // 2
        y = (screen_height - target.height) // 2

        return p.Rectangle(x, y, target.width, target.height)

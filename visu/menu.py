from abc import ABC, abstractmethod
from pydantic import BaseModel
from enum import IntEnum
import json
from pathlib import Path
import pyray as p

from visu.styles import Fonts, Palette
from visu.window import Window


class Button(IntEnum):
    START = 1
    CHEAT = 2
    ESC = 4
    INSTR = 5


class CheatBtn(IntEnum):
    IMMORTAL = 1
    SPEED = 2
    FREEZE = 3
    RETURN = 4


class Highscores(BaseModel):
    highscores: dict[str, int]


class Menu(ABC):
    def __init__(self, width: int, height: int, fonts: Fonts,
                 colour: Palette) -> None:
        self.scores = Highscores(highscores={})
        self.window = Window
        self.width = width
        self.height = height
        self.fonts = fonts
        self.colour = colour
        self.visible = False

    def show(self) -> None:
        self.visible = True

    def hide(self) -> None:
        self.visible = False

    def _exit_msg(
            self, rect: p.Rectangle, action: str) -> None:
        text = f"Press ENTER to {action}."
        font_size = 16
        size = p.measure_text_ex(self.fonts.sans, text, font_size, 0)
        x = rect.x + rect.width - size.x - 6
        y = rect.y + rect.height - size.y - 2
        p.draw_text_ex(
            self.fonts.sans, text, p.Vector2(x, y), font_size, 0,
            self.colour.lightgrey)

    @abstractmethod
    def enter(self) -> int | str | None:
        ...

    @abstractmethod
    def build(self) -> None:
        ...


##################################
# `*_highscores` : anciennes versions adaptees du fonctionnement en list[dict[]], a voir encore...
##################################
def get_highscores(filename: str) -> Highscores:
    try:
        with open(filename, "r") as file:
            data = json.load(file)
        scores = data.get("highscores", {})
        if isinstance(scores, list):
            scores = {
                name: value
                for entry in scores
                for name, value in entry.items()}
        return Highscores(highscores=scores)
    except Exception:
        return Highscores(highscores={})
def update_highscores(
    filename: str, name: str, score: int, scores: dict[str, int]
) -> bool:
    if name in scores:
        return False

    candidates = {name: score, **scores}
    updated_scores = dict(sorted(
        candidates.items(), key=lambda item: item[1], reverse=True))
    with open(filename, "w") as file:
        json.dump({"highscores": updated_scores}, file, indent=2)

    scores.clear()
    scores.update(updated_scores)
    return True


class MainMenu(Menu):
    def __init__(self, highscores: Highscores, fonts: Fonts, colour: Palette) -> None:
        super().__init__(1700, 800, fonts, colour)
        self.highscores = highscores
        path = Path(__file__).resolve().parent.parent / "assets/medals"
        self.medals = [
            p.load_texture(str(path / "gold.png")),
            p.load_texture(str(path / "silver.png")),
            p.load_texture(str(path / "bronze.png"))]

    def show(self) -> None:
        super().show()
        self.selected = Button.START

    def enter(self) -> int:
        """Handle buttons with tab (and shift + tab) and the arrows left-right
        and up-down with pacman effect (first and last are looped)"""
        if not self.visible:
            return 0
        if p.is_key_pressed(p.KEY_ESCAPE):
            return Button.ESC

        btn = [Button.START, Button.CHEAT, Button.INSTR, Button.ESC]
        index = btn.index(self.selected)

        if p.is_key_pressed(p.KEY_TAB):
            if (p.is_key_down(p.KEY_LEFT_SHIFT)
                    or p.is_key_down(p.KEY_RIGHT_SHIFT)):
                index = (index - 1) % len(btn)
            else:
                index = (index + 1) % len(btn)
            self.selected = btn[index]

        elif p.is_key_pressed(p.KEY_UP) or p.is_key_pressed(p.KEY_LEFT):
            index = (index - 1) % len(btn)
            self.selected = btn[index]
        elif p.is_key_pressed(p.KEY_DOWN) or p.is_key_pressed(p.KEY_RIGHT):
            index = (index + 1) % len(btn)
            self.selected = btn[index]

        elif p.is_key_pressed(p.KEY_ENTER) or p.is_key_pressed(p.KEY_KP_ENTER):
            return self.selected

        return 0

    def build(self) -> None:
        if not self.visible:
            return

        px = self.fonts.pixel
        c = self.colour
        rect = self.window.get_rect(self)

        # main menu
        p.draw_rectangle(
            int(rect.x), int(rect.y), self.width, self.height, c.darkgrey)
        p.draw_rectangle_lines(
            int(rect.x), int(rect.y), self.width, self.height, p.WHITE)

        text = "FT_PAC_MAN"
        font_size = 100
        size = p.measure_text_ex(px, text, font_size, 0)
        x = rect.x + (rect.width - size.x) / 2
        y = rect.y + 65
        p.draw_text_ex(px, text, p.Vector2(x, y), font_size, 0, p.WHITE)

        start = p.Rectangle(rect.x + 230, rect.y + 300, 400, 45)
        cheat = p.Rectangle(rect.x + 230, rect.y + 390, 400, 45)
        instr = p.Rectangle(rect.x + 230, rect.y + 480, 400, 45)
        esc = p.Rectangle(rect.x + 230, rect.y + 570, 400, 45)
        self._draw_button(start, "START", Button.START, px, c)
        self._draw_button(cheat, "CHEAT MODE...", Button.CHEAT, px, c)
        self._draw_button(instr, "INSTRUCTIONS", Button.INSTR, px, c)
        self._draw_button(esc, "ESCAPE", Button.ESC, px, c)

        # - highscores
        p.draw_text_ex(
            px, "HIGHSCORES", p.Vector2(rect.x + 999, rect.y + 300),
            30, 0, c.purple)
        top_scores = list(self.highscores.highscores.items())[:10]
        rows_nb = 5

        for i, (name, val) in enumerate(top_scores):
            text = f"{name} : {val}"
            col = i // rows_nb
            row = i % rows_nb
            x = int(p.get_screen_width() / 2 - p.measure_text(text, 20) / 2)
            x = rect.x + 900 + col * 400
            y = rect.y + 375 + row * 60

            medal = self.medals[i] if i < len(self.medals) else None
            if medal is not None:
                mx = rect.x + 861 + col * 400
                my = rect.y + 375 + row * 60
                scale = 32 / medal.width
                p.draw_texture_ex(medal, p.Vector2(mx, my), 0, scale, p.WHITE)

            p.draw_text(text, int(x), int(y), 30, c.blue)

    def _draw_button(
            self, rect: p.Rectangle, text: str, button: Button, font: p.Font,
            colour: Palette) -> None:
        c = colour
        p.draw_rectangle(
            int(rect.x), int(rect.y), int(rect.width), int(rect.height),
            c.blue if self.selected == button else c.darkblue)
        p.draw_text_ex(
            font, text, p.Vector2(rect.x + 32, rect.y + 14), 20, 0, p.WHITE)

    def cleanup(self) -> None:
        for m in self.medals:
            p.unload_texture(m)
        self.medals.clear()


class CheatMenu(Menu):
    def __init__(self, fonts: Fonts, colour: Palette) -> None:
        super().__init__(1700, 800, fonts, colour)

    def show(self) -> None:
        super().show()
        self.selected = CheatBtn.IMMORTAL


    def enter(self) -> int:
        """Handle buttons with tab (and shift + tab) and the arrows left-right
        and up-down with pacman effect (first and last are looped)"""
        if not self.visible:
            return 0
        if p.is_key_pressed(p.KEY_ESCAPE):
            return CheatBtn.RETURN

        btn = [CheatBtn.IMMORTAL, CheatBtn.SPEED, CheatBtn.FREEZE,
               CheatBtn.RETURN]
        index = btn.index(self.selected)

        if p.is_key_pressed(p.KEY_TAB):
            if (p.is_key_down(p.KEY_LEFT_SHIFT)
                    or p.is_key_down(p.KEY_RIGHT_SHIFT)):
                index = (index - 1) % len(btn)
            else:
                index = (index + 1) % len(btn)
            self.selected = btn[index]

        elif p.is_key_pressed(p.KEY_UP) or p.is_key_pressed(p.KEY_LEFT):
            index = (index - 1) % len(btn)
            self.selected = btn[index]
        elif p.is_key_pressed(p.KEY_DOWN) or p.is_key_pressed(p.KEY_RIGHT):
            index = (index + 1) % len(btn)
            self.selected = btn[index]

        elif p.is_key_pressed(p.KEY_ENTER) or p.is_key_pressed(p.KEY_KP_ENTER):
            return self.selected

        return 0

    def build(self) -> None:
        if not self.visible:
            return

        px = self.fonts.pixel
        c = self.colour
        rect = self.window.get_rect(self)

        p.draw_rectangle(
            int(rect.x), int(rect.y), self.width, self.height, c.darkgrey)
        p.draw_rectangle_lines(
            int(rect.x), int(rect.y), self.width, self.height, p.WHITE)

        text = "FT_PAC_MAN"
        font_size = 100
        size = p.measure_text_ex(px, text, font_size, 0)
        x = rect.x + (rect.width - size.x) / 2
        y = rect.y + 65
        p.draw_text_ex(px, text, p.Vector2(x, y), font_size, 0, p.WHITE)
        p.draw_text_pro(
            self.fonts.glitch, "CHEAT MODE",
            p.Vector2(rect.x + 930, rect.y + 160),
            p.Vector2(0, 0), -9, 110, 10, c.red)

        immort = p.Rectangle(rect.x + 230, rect.y + 300, 400, 45)
        speed = p.Rectangle(rect.x + 230, rect.y + 390, 400, 45)
        freeze = p.Rectangle(rect.x + 230, rect.y + 480, 400, 45)
        return_ = p.Rectangle(rect.x + 230, rect.y + 570, 400, 45)
        self._draw_button(immort, "IMMORTALITY", CheatBtn.IMMORTAL, px, c)
        self._draw_button(speed, "PAC-MAN MAX SPEED", CheatBtn.SPEED, px, c)
        self._draw_button(freeze, "FROZEN GHOSTS", CheatBtn.FREEZE, px, c)
        self._draw_button(return_, "RETURN...", CheatBtn.RETURN, px, c)


        # -- description --
        title = {
            CheatBtn.IMMORTAL: (
                "PAC-MAN THE INVICIBLE"),
            CheatBtn.SPEED: (
                "PAC-MAN MAX SPEED"),
            CheatBtn.FREEZE: (
                "FROZEN"),
            CheatBtn.RETURN: ""}

        descriptions = {
            CheatBtn.IMMORTAL: (
                "Pac-Man can't lose a life when he is caught by\n"
                "a ghost or when he touches one."),
            CheatBtn.SPEED: (
                "Pac-Man goes hurrier and ghosts are lazely slower."),
            CheatBtn.FREEZE: (
                "Little ghosts just want to chill ; they won't kill you\n"
                "but don't touch them !\n\n"
                "- Cheat code keys : CTRL"),
            CheatBtn.RETURN: ""}

        text = title[self.selected]
        p.draw_text_ex(px, text, p.Vector2(rect.x + 750, rect.y + 300), 30, 0, c.purple)
        text = descriptions[self.selected]
        p.draw_text(text, int(rect.x + 750), int(rect.y + 400), 30, p.WHITE)


    def _draw_button(
            self, rect: p.Rectangle, text: str, button: CheatBtn, font: p.Font,
            colour: Palette) -> None:
        c = colour
        p.draw_rectangle(
            int(rect.x), int(rect.y), int(rect.width), int(rect.height),
            c.blue if self.selected == button else c.darkblue)
        p.draw_text_ex(
            font, text, p.Vector2(rect.x + 32, rect.y + 14), 20, 0, p.WHITE)


class FinalMenu(Menu):
    def __init__(self, fonts: Fonts, colour: Palette) -> None:
        super().__init__(950, 300, fonts, colour)
        self.window = Window
        self.name: str = ""
        self.cursor = p.load_texture(
            str(Path(__file__).resolve().parent.parent / "assets/icon/pm.png"))
        self.message: str = ""

    def show(self) -> None:
        super().show()
        self.name = ""
        self.message = ""

    def enter(self) -> str | None:
        if not self.visible:
            return None
        key = p.get_char_pressed()
        if key > 0 and len(self.name) < 10:
            c = chr(key)
            if c.isalnum() or c == " ":
                self.name += c
        if p.is_key_pressed(p.KEY_BACKSPACE):
            self.name = self.name[:-1]
        if p.is_key_pressed(p.KEY_ENTER) or p.is_key_pressed(p.KEY_KP_ENTER):
            if self.name:
                return self.name
        return None

    def build(self) -> None:
        if not self.visible:
            return

        px = self.fonts.pixel
        c = self.colour
        self.width = 950
        self.height = 300
        rect = self.window.get_rect(self)

        p.draw_rectangle(
            0, 0, p.get_screen_width(), p.get_screen_height(), c.alphagrey)
        p.draw_rectangle(
            int(rect.x), int(rect.y), self.width, self.height, c.darkgrey)
        p.draw_rectangle_lines(
            int(rect.x), int(rect.y), self.width, self.height, p.WHITE)

        input = p.Rectangle(rect.x + 270, rect.y + 140, 390, 50)
        p.draw_rectangle_rec(input, c.darkblue)
        p.draw_rectangle_lines(
            int(input.x), int(input.y), int(input.width),
            int(input.height), c.red)

        p.draw_text_ex(px, "How is named this pacman ?",
                       p.Vector2(rect.x + 90, rect.y + 55), 30, 0, c.purple)
        p.draw_text_ex(
            px, self.name,  p.Vector2(rect.x + 280, rect.y + 150),
            30, 0, p.WHITE)
        cursor_x = (
            rect.x + 280 + p.measure_text_ex(px, self.name, 30, 0).x)
        p.draw_texture_ex(
            self.cursor,  p.Vector2(cursor_x, rect.y + 140),
            0, 50 / self.cursor.width, p.WHITE)
        if self.message:
            p.draw_text_ex(
                px, self.message,  p.Vector2(rect.x + 275, rect.y + 205),
                20, 0, p.WHITE)

        self._exit_msg(rect, "validate")

    def cleanup(self) -> None:
        if self.cursor is not None:
            p.unload_texture(self.cursor)
            self.cursor = None


class Instructions(Menu):
    def __init__(self, fonts: Fonts, colour: Palette) -> None:
        super().__init__(999, 720, fonts, colour)
        self.window = Window
        self.show_exit_msg = True


    def enter(self) -> bool | None:
        if not self.visible:
            return None
        if (p.is_key_pressed(p.KEY_ESCAPE)
                or p.is_key_pressed(p.KEY_ENTER)
                or p.is_key_pressed(p.KEY_KP_ENTER)):
            return True
        return None

    def build(self, pause: bool = False) -> None:
        if not self.visible:
            return

        px = self.fonts.pixel
        c = self.colour
        rect = self.window.get_rect(self)

        p.draw_rectangle(
            0, 0, p.get_screen_width(), p.get_screen_height(), c.alphagrey)
        p.draw_rectangle(
            int(rect.x), int(rect.y), self.width, self.height, c.darkgrey)
        p.draw_rectangle_lines(
            int(rect.x), int(rect.y), self.width, self.height, p.WHITE)

        p.draw_text_ex(px, "Instructions",
                       p.Vector2(rect.x + 90, rect.y + 55), 30, 0, c.purple)
        text = [
            "ARROW keys. . . . . . . . Move",
            "SPACE . . . . . . . . . . Play-pause", "",
            "ESC . . . . . . . . . . . Back to menu"]
        for index, line in enumerate(text):
            p.draw_text_ex(
                px, line, p.Vector2(rect.x + 90, rect.y + 135 + index * 42),
                22, 0, p.WHITE)

        p.draw_text_ex(px, "Cheat mode codes",
                       p.Vector2(rect.x + 90, rect.y + 400), 30, 0, c.purple)
        text = [
            "TAB . . . . . . . . . . . Skip level", "",
            "For frozen ghosts mode :",
            "CTRL keys . . . . . . . . Freeze ghosts"]
        for index, line in enumerate(text):
            p.draw_text_ex(
                px, line, p.Vector2(rect.x + 90, rect.y + 455 + index * 42),
                22, 0, p.WHITE)

        if self.show_exit_msg:
            self._exit_msg(rect, "return")




####################################################################################
# ajouter les differents onglets de triches en sous-menu
# animer les fantomes bleus et blancs
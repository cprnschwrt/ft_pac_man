from dataclasses import dataclass
from pathlib import Path
import pyray as p


@dataclass
class Fonts:
    glitch: p.Font
    pixel: p.Font
    sans: p.Font


def load_fonts() -> Fonts:
    dir = Path(__file__).resolve().parent.parent / "assets/fonts"
    glitch = p.load_font(str(dir / "RubikGlitch.ttf"))
    pixel = p.load_font(str(dir / "PressStart2P.ttf"))
    sans = p.load_font(str(dir / "GoogleSans.ttf"))
    return Fonts(glitch=glitch, pixel=pixel, sans=sans)


def cleanup_fonts(fonts: Fonts) -> None:
    p.unload_font(fonts.glitch)
    p.unload_font(fonts.pixel)
    p.unload_font(fonts.sans)


class Palette():
    def __init__(self) -> None:
        self.blue = p.Color(80, 150, 255, 255)
        self.darkblue = p.Color(30, 30, 100, 255)
        self.cyan = p.Color(0, 210, 210, 255)
        self.green = p.Color(70, 150, 70, 255)
        self.grey = p.Color(50, 50, 55, 255)
        self.alphagrey = p.Color(0, 0, 0, 120)
        self.darkgrey = p.Color(30, 30, 35, 255)
        self.lightgrey = p.Color(170, 170, 170, 255)
        self.orange = p.Color(230, 150, 40, 255)
        self.pink = p.Color(240, 90, 240, 255)
        self.purple = p.Color(170, 50, 170, 255)
        self.red = p.Color(220, 70, 70, 255)
        self.yellow = p.Color(230, 210, 0, 255)

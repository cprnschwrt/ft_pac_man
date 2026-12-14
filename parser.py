from pydantic import BaseModel, Field, model_validator, PositiveInt
from random import randint
import os
import re
import json


class Level(BaseModel):
    width: int = Field(..., ge=1, le=1000)
    height: int = Field(..., ge=1, le=1000)
    seed: int = Field(default_factory=lambda: randint(0, 999))

    @model_validator(mode='after')
    def check_maze_size(self) -> None:
        if self.width < 10 or self.height < 10:
            print("Small maze: 42 pattern won't be displayed")
        return self


class Config(BaseModel):
    highscore_filename: str
    levels: list[Level] = Field(..., min_length=1)
    lives: PositiveInt
    pacgum: PositiveInt
    points_per_pacgum: PositiveInt
    points_per_super_pacgum: PositiveInt
    points_per_ghost: PositiveInt
    level_max_time: PositiveInt

    @model_validator(mode='after')
    def check_points_sytem(self) -> None:
        if self.points_per_pacgum > self.points_per_super_pacgum:
            raise ValueError("super pacgums must be ",
                "worth more points than regular pacgums")
        if self.points_per_super_pacgum > self.points_per_ghost:
            raise ValueError("ghosts must be ",
                "worth more points than super pacgums")
        return self


class Parser:

    def parse_config_file(self, file_path: str) -> Config:
        split_path = os.path.splitext(file_path)
        if split_path[1] != ".json":
            raise ValueError("Config must be a .JSON file.")

        try:
            with open(file_path, 'r') as file:
                raw = file.read()
                if "#" in raw:
                    raw = re.sub("#.*\n", "", raw)
                if "//" in raw:
                    raw = re.sub("//.*\n", "", raw)
                if "/*" in raw:
                    raw = re.sub(r"/\*.*?\*/", "", raw, flags=re.DOTALL)
            return Config.model_validate_json(raw)

        except json.decoder.JSONDecodeError:
            raise ValueError("Problems with JSON text format.")

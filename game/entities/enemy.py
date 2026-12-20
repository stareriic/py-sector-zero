import math

import pygame

from ..engine.animation import Animation
from ..path import SPRITES_DIR


class Enemy:
    """Фнимация одного противника."""

    def __init__(self, kind: str, x: float, y: float, stats: dict) -> None:
        self.kind = kind
        self.x, self.y = x, y
        self.scale = float(stats["scale"])
        self.vertical_shift = float(stats["vertical_shift"])
        interval = float(stats["animation_time"])

        directory = SPRITES_DIR / "enemies" / stats["sprite_directory"] / "idle"
        self.animation = Animation(directory, interval, loop=True)
        self.animation.play()

    def update(self, delta_time: float) -> None:
        self.animation.update(delta_time)

    @property
    def image(self) -> pygame.Surface:
        return self.animation.image

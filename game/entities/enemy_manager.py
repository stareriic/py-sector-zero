import json
import math

import pygame

from ..path import ENEMIES_FILE
from ..world.map import Map
from .enemy import Enemy


class EnemyManager:
    """Создаёт противников из описания уровня и обновляет их анимации."""

    def __init__(self, game_map: Map, spawns: list[dict]) -> None:
        self.game_map = game_map
        self.enemies: list[Enemy] = []
        with ENEMIES_FILE.open(encoding="utf-8") as file:
            types = json.load(file)

        for spawn in spawns:
            kind = spawn["type"]
            x, y = float(spawn["x"]), float(spawn["y"])
            self.enemies.append(Enemy(kind, x, y, types[kind]))

    def update(self, delta_time: float) -> None:
        for enemy in self.enemies:
            enemy.update(delta_time)

    def draw_debug(self, screen: pygame.Surface) -> None:
        """Отмечает противников на карте F3 независимо от видимости."""
        size = self.game_map.tile_size(screen)
        for enemy in self.enemies:
            center = round(enemy.x * size), round(enemy.y * size)
            pygame.draw.circle(screen, "red", center, max(2, round(size * 0.16)))

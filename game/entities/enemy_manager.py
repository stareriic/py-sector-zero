import json
import math

import pygame

from ..path import ENEMIES_FILE
from ..world.map import Map
from .enemy import Enemy


class EnemyManager:
    """Создаёт противников из описания уровня и обновляет их поведение."""

    def __init__(self, game_map: Map, spawns: list[dict]) -> None:
        self.game_map = game_map
        self.enemies: list[Enemy] = []
        with ENEMIES_FILE.open(encoding="utf-8") as file:
            types = json.load(file)

        for spawn in spawns:
            kind = spawn["type"]
            x, y = float(spawn["x"]), float(spawn["y"])
            enemy = Enemy(kind, x, y, types[kind])
            self.enemies.append(enemy)

    def is_free(self, x: float, y: float, radius: float, ignore: Enemy | None = None) -> bool:
        """Проверяет расстояние до остальных противников."""
        return all(math.hypot(x - e.x, y - e.y) >= radius + e.radius
                   for e in self.enemies if e is not ignore)

    def update(self, delta_time: float, player, raycaster) -> int:
        """Возвращает число атак за кадр, включая промахи."""
        attacks = 0
        for enemy in self.enemies:
            before = enemy.attack_count
            enemy.update(delta_time, player, raycaster, self)
            attacks += enemy.attack_count - before
        return attacks

    def draw_debug(self, screen: pygame.Surface) -> None:
        """Отмечает противников на карте F3 независимо от видимости."""
        size = self.game_map.tile_size(screen)
        for enemy in self.enemies:
            center = round(enemy.x * size), round(enemy.y * size)
            pygame.draw.circle(screen, "red", center, max(2, round(size * 0.16)))

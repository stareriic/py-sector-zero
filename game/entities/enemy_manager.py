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
                   for e in self.enemies if e is not ignore and e.is_alive)

    def handle_shot(self, player, raycaster, damage: int) -> Enemy | None:
        """Выбирает ближайший живой круг на луче прицела до первой стены."""
        if not player.is_alive or damage <= 0:
            return None
        nearest = raycaster.cast_ray(player.x, player.y, player.angle)[0]
        ux, uy = math.cos(player.angle), math.sin(player.angle)
        target = None
        for enemy in self.enemies:
            if not enemy.is_alive:
                continue
            dx, dy = enemy.x - player.x, enemy.y - player.y
            along = dx * ux + dy * uy
            lateral = dx * uy - dy * ux
            if along <= 0 or abs(lateral) > enemy.radius:
                continue

            entry = along - math.sqrt(max(0.0, enemy.radius ** 2 - lateral ** 2))
            if entry < nearest:
                target = enemy
                nearest = entry
        if target is not None:
            target.take_damage(damage)
        return target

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
            if not enemy.is_alive:
                continue
            center = round(enemy.x * size), round(enemy.y * size)
            pygame.draw.circle(screen, "red", center, max(2, round(size * 0.16)))

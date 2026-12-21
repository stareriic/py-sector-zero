import math
from enum import Enum
from random import random

import pygame

from ..engine.animation import Animation
from ..path import SPRITES_DIR
from ..world.pathfinding import find_path


class EnemyState(Enum):
    IDLE = "idle"
    CHASE = "chase"
    SEARCH = "search"
    HOLD = "hold"
    ATTACK = "attack"
    PAIN = "pain"
    DEATH = "death"


class Enemy:
    """Противник запоминает только последнюю видимую клетку игрока."""

    def __init__(self, kind: str, x: float, y: float, stats: dict) -> None:
        self.kind = kind
        self.x, self.y = x, y
        self.scale = float(stats["scale"])
        self.vertical_shift = float(stats["vertical_shift"])
        self.speed = float(stats["speed"])
        self.radius = float(stats["radius"])
        self.stop_distance = float(stats["stop_distance"])
        interval = float(stats["animation_time"])
        self.health = stats["health"]
        self.attack_damage = stats["attack_damage"]
        self.attack_delay = float(stats["attack_delay"])
        self.accuracy = float(stats["accuracy"])
        self.attack_count = 0
        self.attack_timer = 0.0

        directory = SPRITES_DIR / "enemies" / stats["sprite_directory"]
        self.idle = Animation(directory / "idle", interval, loop=True)
        self.walk = Animation(directory / "walk", interval, loop=True)
        self.pain = Animation(directory / "pain", interval)
        self.death = Animation(directory / "death", interval, hold_last_frame=True)
        self.attack_animation = Animation(directory / "attack", interval)

        frames = len(self.attack_animation.frames)
        self.attack_duration = min(self.attack_delay, frames * interval)
        self.attack_animation.frame_time = self.attack_duration / frames
        self.animation = self.idle
        self.animation.play()
        self.state = EnemyState.IDLE
        self.last_seen = None
        self.route = []
        self.route_key = None

    @property
    def image(self) -> pygame.Surface:
        return self.animation.image

    @property
    def map_pos(self) -> tuple[int, int]:
        return math.floor(self.x), math.floor(self.y)

    @property
    def is_alive(self) -> bool:
        return self.health > 0

    def take_damage(self, damage: int) -> None:
        """Попадание прерывает атаку. Смерть необратима до перезапуска."""
        if not self.is_alive or damage <= 0:
            return
        self.health = max(0, self.health - damage)
        self.attack_timer = 0.0
        self.state = EnemyState.PAIN if self.is_alive else EnemyState.DEATH
        self.animation = self.pain if self.is_alive else self.death
        self.animation.play()

    def update(self, dt, player, raycaster, manager) -> None:
        if not self.is_alive:
            self.death.update(dt)
            return
        if self.state == EnemyState.PAIN:
            self.pain.update(dt)
            if self.pain.playing:
                return

        before = self.x, self.y
        self._follow(dt, player, raycaster, manager)
        if self.state == EnemyState.HOLD:
            self._attack(dt, player)
        else:
            self.attack_timer = 0.0

        if self.state == EnemyState.ATTACK:
            self.animation = self.attack_animation
            return

        animation = self.walk if before != (self.x, self.y) else self.idle
        if animation is not self.animation:
            self.animation = animation
            self.animation.play()
        self.animation.update(dt)

    def _attack(self, dt: float, player) -> None:
        """Одна попытка попадания за интервал непрерывной видимости в радиусе атаки."""
        self.attack_timer += dt
        if self.attack_timer + 1e-10 >= self.attack_delay:
            self.attack_timer = max(0.0, self.attack_timer - self.attack_delay)
            self.attack_count += 1
            if random() < self.accuracy:
                player.take_damage(self.attack_damage)
            if not player.is_alive:
                self.state = EnemyState.IDLE
                self.attack_timer = 0.0
                self.last_seen = None
                return

        elapsed = self.attack_timer - (self.attack_delay - self.attack_duration)
        if elapsed >= 0:
            self.state = EnemyState.ATTACK
            frame = int(elapsed / self.attack_animation.frame_time)
            self.attack_animation.frame_index = min(frame, len(self.attack_animation.frames) - 1)

    def _follow(self, dt, player, raycaster, manager) -> None:
        """Переходы между ожиданием, погоней, поиском и удержанием дистанции."""
        if not player.is_alive:
            self.last_seen = None
            self.state = EnemyState.IDLE
            return

        dx, dy = player.x - self.x, player.y - self.y
        distance = math.hypot(dx, dy)
        wall_distance = raycaster.cast_ray(self.x, self.y, math.atan2(dy, dx))[0]
        step = self.speed * dt
        if distance < wall_distance:
            self.last_seen = player.map_pos
            stop = max(self.stop_distance, player.radius + self.radius)
            if distance <= stop + 1e-8:
                self.state = EnemyState.HOLD
                return
            self.state = EnemyState.CHASE
            if self.route_key and self.route_key[0] == self.last_seen and self.route:
                self._follow_route(min(step, distance - stop), player, manager)
                return
            before = self.x, self.y
            if self._move(player.pos, min(step, distance - stop), player, manager):
                self.route_key = None
                return
            self.x, self.y = before
        elif self.last_seen is not None:
            self.state = EnemyState.SEARCH
        else:
            self.state = EnemyState.IDLE
            return

        self._follow_route(step, player, manager)

    def _follow_route(self, step, player, manager) -> None:
        """Перестройка маршрут при смене цели или занятых клеток."""
        blocked = {other.map_pos for other in manager.enemies if other is not self and other.is_alive}
        key = self.last_seen, blocked
        if key != self.route_key:
            self.route_key = key
            path = find_path(manager.game_map, self.map_pos, self.last_seen, blocked)
            self.route = [(x + 0.5, y + 0.5) for x, y in path]
            if self.route:
                x, y = self.map_pos
                self.route.insert(0, (x + 0.5, y + 0.5))
        while self.route and math.dist((self.x, self.y), self.route[0]) < 1e-8:
            self.route.pop(0)
        if self.route:
            self._move(self.route[0], step, player, manager)
        elif self.state == EnemyState.SEARCH and self.map_pos == self.last_seen:
            self.last_seen = self.route_key = None
            self.state = EnemyState.IDLE

    def _move(self, target, step, player, manager) -> bool:
        """Проверяет каждый короткий шаг против стен и остальных персонажей."""
        dx, dy = target[0] - self.x, target[1] - self.y
        length = math.hypot(dx, dy)
        if not length or not step:
            return False
        distance = min(step, length)
        count = math.ceil(distance / self.radius)
        for _ in range(count):
            x = self.x + dx / length * distance / count
            y = self.y + dy / length * distance / count
            if not manager.game_map.can_fit(x, y, self.radius):
                return False
            if not manager.is_free(x, y, self.radius, self):
                return False
            if math.hypot(x - player.x, y - player.y) < self.radius + player.radius:
                return False
            self.x, self.y = x, y
        return True

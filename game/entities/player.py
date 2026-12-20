import json
import math

import pygame

from ..path import PLAYER_FILE


class Player:
    """Управление, движение и здоровье игрока."""

    def __init__(self, game, data: dict) -> None:
        self.game = game
        self.x = float(data["x"])
        self.y = float(data["y"])
        self.angle = float(data["angle"])

        stats = self._load_stats()
        self.speed = stats["speed"]
        self.rotation_speed = stats["rotation_speed"]
        self.radius = stats["radius"]
        self.max_health = stats["max_health"]
        self.health = self.max_health
        self.recovery_delay = stats["recovery_delay"]
        self.recovery_amount = stats["recovery_amount"]
        self.recovery_timer = 0.0

        self.mouse_sensitivity = game.config.get_float("controls", "mouse_sensitivity")
        self.key_forward = self._get_key("move_forward")
        self.key_backward = self._get_key("move_backward")
        self.key_left = self._get_key("move_left")
        self.key_right = self._get_key("move_right")

    @staticmethod
    def _load_stats() -> dict:
        """Читает и проверяет характеристики при создании игрока."""
        with PLAYER_FILE.open(encoding="utf-8") as file:
            stats = json.load(file)
        for key in ("speed", "rotation_speed", "radius", "recovery_delay"):
            value = stats.get(key)
        for key in ("max_health", "recovery_amount"):
            value = stats.get(key)
        return stats

    @property
    def is_alive(self) -> bool:
        """Жив ли."""
        return self.health > 0

    def take_damage(self, damage: int) -> None:
        """Снимает здоровье и начинает отсчёт до восстановления заново."""
        if not self.is_alive or damage == 0:
            return
        self.health = max(0, self.health - damage)
        self.recovery_timer = 0.0

    def recover_health(self) -> None:
        """Восстанавливает здоровье за прошедшие интервалы игрового времени."""
        if not self.is_alive or self.health >= self.max_health:
            return

        self.recovery_timer += self.game.delta_time
        while self.recovery_timer + 1e-12 >= self.recovery_delay:
            self.health = min(self.max_health, self.health + self.recovery_amount)
            if self.health == self.max_health:
                self.recovery_timer = 0.0
                break
            self.recovery_timer = max(0.0, self.recovery_timer - self.recovery_delay)

    def _get_key(self, action: str) -> int:
        """Преобразует имя клавиши из INI в код Pygame."""
        name = self.game.config.get("controls", action).lower()
        return pygame.key.key_code("return" if name == "enter" else name)

    def mouse_control(self) -> None:
        """Смещение мыши уже накоплено за кадр, поэтому время не умножаем."""
        dx, _ = pygame.mouse.get_rel()
        self.angle += dx * self.mouse_sensitivity

    def keyboard_rotation(self, keys) -> None:
        """Поворачивает камеру стрелками"""
        direction = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        self.angle += direction * self.rotation_speed * self.game.delta_time

    def movement(self, keys) -> None:
        """Нормализует направление"""
        forward = keys[self.key_forward] - keys[self.key_backward]
        strafe = keys[self.key_right] - keys[self.key_left]
        length = math.hypot(forward, strafe)
        if not length:
            return

        step = self.speed * self.game.delta_time / length
        sin_a = math.sin(self.angle)
        cos_a = math.cos(self.angle)
        dx = (forward * cos_a - strafe * sin_a) * step
        dy = (forward * sin_a + strafe * cos_a) * step
        self.check_wall_collision(dx, dy)

    def can_move(self, x: float, y: float) -> bool:
        """Проверяет пересечение круга игрока с ближайшими клетками стен."""
        r = self.radius
        for row in range(math.floor(y - r), math.floor(y + r) + 1):
            for col in range(math.floor(x - r), math.floor(x + r) + 1):
                if not self.game.map.is_wall(col, row):
                    continue

                closest_x = max(col, min(x, col + 1))
                closest_y = max(row, min(y, row + 1))
                if (x - closest_x) ** 2 + (y - closest_y) ** 2 < r ** 2:
                    return False
        return True

    def check_wall_collision(self, dx: float, dy: float) -> None:
        """Делит длинный шаг на короткие и разрешает скольжение вдоль стен."""
        steps = max(1, math.ceil(math.hypot(dx, dy) / self.radius))
        dx /= steps
        dy /= steps
        for _ in range(steps):
            if self.can_move(self.x + dx, self.y):
                self.x += dx
            if self.can_move(self.x, self.y + dy):
                self.y += dy

    def draw(self) -> None:
        """Отрисовывает игрока на двумерной карте."""
        size = self.game.map.tile_size(self.game.screen)
        screen_x = int(self.x * size)
        screen_y = int(self.y * size)
        direction_length = 40

        pygame.draw.line(
            self.game.screen,
            "yellow",
            (screen_x, screen_y),
            (
                screen_x + direction_length * math.cos(self.angle),
                screen_y + direction_length * math.sin(self.angle),
            ),
            2,
        )
        radius = max(1, round(self.radius * size))
        pygame.draw.circle(self.game.screen, "green", (screen_x, screen_y), radius)

    def update(self) -> None:
        """Обновляет состояние игрока."""
        if not self.is_alive:
            return

        self.recover_health()
        keys = pygame.key.get_pressed()
        self.mouse_control()
        self.keyboard_rotation(keys)
        self.angle %= math.tau
        self.movement(keys)

    @property
    def pos(self) -> tuple[float, float]:
        """Возвращает мировые координаты игрока."""
        return self.x, self.y

    @property
    def map_pos(self) -> tuple[int, int]:
        """Возвращает координаты клетки карты."""
        return math.floor(self.x), math.floor(self.y)

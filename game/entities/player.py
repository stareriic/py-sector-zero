import math

import pygame


class Player:
    """Игрок и его перемещение по игровому миру."""

    def __init__(self, game, data: dict) -> None:
        self.game = game
        self.x = float(data["x"])
        self.y = float(data["y"])
        self.angle = float(data["angle"])

        self.speed = 5.0
        self.rotation_speed = 2.5
        self.radius = 0.2
        self.mouse_sensitivity = game.config.get_float("controls", "mouse_sensitivity")
        self.key_forward = self._get_key("move_forward")
        self.key_backward = self._get_key("move_backward")
        self.key_left = self._get_key("move_left")
        self.key_right = self._get_key("move_right")

    def _get_key(self, action: str) -> int:
        """Преобразует имя клавиши из INI в код Pygame."""
        name = self.game.config.get("controls", action).lower()
        return pygame.key.key_code("return" if name == "enter" else name)

    def mouse_control(self) -> None:
        """Смещение мыши уже накоплено за кадр, поэтому время не умножаем."""
        dx, _ = pygame.mouse.get_rel()
        self.angle += dx * self.mouse_sensitivity

    def keyboard_rotation(self, keys) -> None:
        """Поворачивает камеру стрелками с заданной угловой скоростью."""
        direction = keys[pygame.K_RIGHT] - keys[pygame.K_LEFT]
        self.angle += direction * self.rotation_speed * self.game.delta_time

    def movement(self, keys) -> None:
        """Нормализует направление и переводит его из локальных осей в мировые."""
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

                # Ближайшая к центру игрока точка прямоугольника стены.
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

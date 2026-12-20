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

    def movement(self) -> None:
        """Обрабатывает движение и поворот игрока."""
        keys = pygame.key.get_pressed()
        sin_a = math.sin(self.angle)
        cos_a = math.cos(self.angle)
        speed = self.speed * self.game.delta_time

        dx = 0.0
        dy = 0.0

        if keys[pygame.K_w]:
            dx += cos_a * speed
            dy += sin_a * speed
        if keys[pygame.K_s]:
            dx -= cos_a * speed
            dy -= sin_a * speed
        if keys[pygame.K_a]:
            dx += sin_a * speed
            dy -= cos_a * speed
        if keys[pygame.K_d]:
            dx -= sin_a * speed
            dy += cos_a * speed

        self.check_wall_collision(dx, dy)

        rotation = self.rotation_speed * self.game.delta_time
        if keys[pygame.K_LEFT]:
            self.angle -= rotation
        if keys[pygame.K_RIGHT]:
            self.angle += rotation

        self.angle %= math.tau

    def can_move(self, x: float, y: float) -> bool:
        """Проверяет, свободна ли клетка по мировым координатам."""
        return not self.game.map.is_wall(math.floor(x), math.floor(y))

    def check_wall_collision(self, dx: float, dy: float) -> None:
        """Перемещает игрока по каждой оси отдельно для скольжения вдоль стен."""
        new_x = self.x + dx
        if self.can_move(new_x, self.y):
            self.x = new_x

        new_y = self.y + dy
        if self.can_move(self.x, new_y):
            self.y = new_y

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
        pygame.draw.circle(self.game.screen, "green", (screen_x, screen_y), 15)

    def update(self) -> None:
        """Обновляет состояние игрока."""
        self.movement()

    @property
    def pos(self) -> tuple[float, float]:
        """Возвращает мировые координаты игрока."""
        return self.x, self.y

    @property
    def map_pos(self) -> tuple[int, int]:
        """Возвращает координаты клетки карты."""
        return math.floor(self.x), math.floor(self.y)

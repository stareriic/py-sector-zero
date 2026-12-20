import math

import pygame


class Map:
    """0 это проходы, а цифра положительная - стенка."""

    def __init__(self, mini_map: list[list[int]]) -> None:
        self.height = len(mini_map)
        self.width = len(mini_map[0])
        self.world_map: dict[tuple[int, int], int] = {}

        for y, row in enumerate(mini_map):
            for x, value in enumerate(row):
                if value != 0:
                    self.world_map[x, y] = value

    def is_wall(self, x: int, y: int) -> bool:
        """Объявляет стены за пространством недоступным к проходу."""
        if not (0 <= x < self.width and 0 <= y < self.height):
            return True
        return (x, y) in self.world_map

    def can_fit(self, x: float, y: float, r: float) -> bool:
        """Проверяет круг игрока или противника на пересечение со стенами."""
        for row in range(math.floor(y - r), math.floor(y + r) + 1):
            for col in range(math.floor(x - r), math.floor(x + r) + 1):
                if not self.is_wall(col, row):
                    continue

                closest_x = max(col, min(x, col + 1))
                closest_y = max(row, min(y, row + 1))
                if (x - closest_x) ** 2 + (y - closest_y) ** 2 < r ** 2:
                    return False
        return True

    def get_tile(self, x: int, y: int) -> int:
        """Возвращает тип стены или 0 для прохода внутри карты."""
        return self.world_map.get((x, y), 0)

    def tile_size(self, screen: pygame.Surface) -> int:
        """Возвращает размер клетки в пикселях для карты и игрока."""
        size = min(screen.get_width() // self.width, screen.get_height() // self.height)
        if size < 1:
            raise ValueError("Окно слишком мало для отображения карты")
        return size

    def draw(self, screen: pygame.Surface) -> None:
        """Рисует контуры стен в масштабе окна."""
        size = self.tile_size(screen)
        for x, y in self.world_map:
            pygame.draw.rect(screen, "darkgray", (x * size, y * size, size, size), 2)

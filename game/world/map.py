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

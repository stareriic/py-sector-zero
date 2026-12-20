import pygame


class Renderer:
    """Вид настраиваем от первого лица по результатам трассировки лучей."""

    CEILING = (29, 36, 49)
    FLOOR = (65, 56, 52)
    WALL_COLORS = {1: (149, 175, 190), 2: (219, 132, 76)}

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen

    def draw(self, rays: list[tuple[float, float, int, float]]) -> None:
        """Каждому лучу соответствует один столбец экрана."""
        width, height = self.screen.get_size()
        horizon = height // 2
        self.screen.fill(self.CEILING)
        self.screen.fill(self.FLOOR, (0, horizon, width, height - horizon))

        for x, (depth, wall_height, wall_id, _) in enumerate(rays):
            if not wall_id:
                continue

            half = max(0.5, wall_height / 2)
            top = max(0, int(horizon - half))
            bottom = min(height - 1, int(horizon + half))

            base = self.WALL_COLORS.get(wall_id, (180, 180, 180))
            brightness = 1 / (1 + 0.18 * depth)
            color = tuple(round(channel * brightness) for channel in base)
            pygame.draw.line(self.screen, color, (x, top), (x, bottom))

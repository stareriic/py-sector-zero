import math
import pygame


class Raycaster:
    """Считаем лучи."""

    def __init__(self, game) -> None:
        self.game = game
        self.ray_casting_result = []
        self.debug_hits: list[tuple[float, float]] = []

        self.fov = math.radians(
            self.game.config.get_float("graphics", "fov")
        )
        self.num_rays = self.game.screen.get_width()
        self.delta_angle = self.fov / self.num_rays
        self.max_steps = max(game.map.width, game.map.height)
        self.screen_distance = self.num_rays / (2 * math.tan(self.fov / 2))

    def cast_ray(self, ox: float, oy: float, angle: float) -> tuple[float, int, float, float, float]:
        """Ближайшее пересечение"""
        sin_a, cos_a = math.sin(angle), math.cos(angle)
        horizontal = self._cast_horizontal(ox, oy, sin_a, cos_a)
        vertical = self._cast_vertical(ox, oy, sin_a, cos_a)
        return min(horizontal, vertical, key=lambda hit: hit[0])

    def ray_cast(self) -> None:
        """Запускает лучи от перса по всему углу обзора."""
        self.ray_casting_result.clear()
        self.debug_hits.clear()

        ox, oy = self.game.player.pos
        player_angle = self.game.player.angle
        ray_angle = player_angle - self.fov / 2

        for ray in range(self.num_rays):
            depth, texture, offset, hit_x, hit_y = self.cast_ray(ox, oy, ray_angle)

            corrected_depth = depth * math.cos(
                player_angle - ray_angle
            )
            height = self.screen_distance / max(corrected_depth, 0.0001)
            self.ray_casting_result.append((corrected_depth, height, texture, offset))

            if ray % 32 == 0 or ray == self.num_rays - 1:
                if math.isfinite(depth):
                    self.debug_hits.append((hit_x, hit_y))
            ray_angle += self.delta_angle

    def _cast_horizontal(self, ox: float, oy: float, sin_a: float, cos_a: float) -> tuple[float, int, float, float, float]:
        """Находит пересечение луча с горизонтальными линиями карты."""
        if abs(sin_a) < 1e-8:
            return float("inf"), 0, 0.0, ox, oy

        y_map = math.floor(oy)
        y_horizontal = y_map + 1 if sin_a > 0 else y_map - 1e-6
        step_y = 1 if sin_a > 0 else -1

        depth = (y_horizontal - oy) / sin_a
        x_horizontal = ox + depth * cos_a
        delta_depth = step_y / sin_a
        step_x = delta_depth * cos_a

        for _ in range(self.max_steps):
            tile = math.floor(x_horizontal), math.floor(y_horizontal)
            if tile in self.game.map.world_map:
                return (
                    depth,
                    self.game.map.world_map[tile],
                    x_horizontal % 1,
                    x_horizontal,
                    y_horizontal,
                )

            x_horizontal += step_x
            y_horizontal += step_y
            depth += delta_depth

        return float("inf"), 0, 0.0, ox, oy

    def _cast_vertical(self, ox: float, oy: float, sin_a: float, cos_a: float) -> tuple[float, int, float, float, float]:
        """Находит пересечение луча с вертикальными линиями карты."""
        if abs(cos_a) < 1e-8:
            return float("inf"), 0, 0.0, ox, oy

        x_map = math.floor(ox)
        x_vertical = x_map + 1 if cos_a > 0 else x_map - 1e-6
        step_x = 1 if cos_a > 0 else -1

        depth = (x_vertical - ox) / cos_a
        y_vertical = oy + depth * sin_a
        delta_depth = step_x / cos_a
        step_y = delta_depth * sin_a

        for _ in range(self.max_steps):
            tile = math.floor(x_vertical), math.floor(y_vertical)
            if tile in self.game.map.world_map:
                return (
                    depth,
                    self.game.map.world_map[tile],
                    y_vertical % 1,
                    x_vertical,
                    y_vertical,
                )

            x_vertical += step_x
            y_vertical += step_y
            depth += delta_depth

        return float("inf"), 0, 0.0, ox, oy

    def draw_debug(self) -> None:
        """Рисует линии от игрока до подсчитанных точек попадания."""
        screen = self.game.screen
        size = self.game.map.tile_size(screen)
        ox, oy = self.game.player.pos
        start = round(ox * size), round(oy * size)

        for hit_x, hit_y in self.debug_hits:
            end = round(hit_x * size), round(hit_y * size)
            pygame.draw.line(screen, "yellow", start, end, 2)

    def update(self) -> None:
        self.ray_cast()

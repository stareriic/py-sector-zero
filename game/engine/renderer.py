import math

import pygame

from ..path import TEXTURES_DIR


class Renderer:
    """Отрисовывает вид от первого лица по результатам Raycasting."""

    FLOOR = (65, 56, 52)

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        self.width, self.height = screen.get_size()
        self.horizon = self.height // 2
        self.wall_textures = self._load_wall_textures()

        sky = pygame.image.load(TEXTURES_DIR / "sky.JPG").convert()
        self.sky = pygame.transform.scale(sky, (self.width, self.horizon))

    @staticmethod
    def _load_wall_textures() -> dict[int, pygame.Surface]:
        """Загружает PNG-текстуры стен по числовому имени файла."""
        textures = {}
        for path in (TEXTURES_DIR / "walls").glob("*.png"):
            if path.stem.isdecimal():
                textures[int(path.stem)] = pygame.image.load(path).convert()
        return textures

    def draw(
        self,
        rays: list[tuple[float, float, int, float]],
        angle: float,
    ) -> None:
        """Отрисовывает небо, пол и текстурированные стены."""
        self._draw_background(angle)

        for x, (depth, wall_height, wall_id, offset) in enumerate(rays):
            if wall_id in self.wall_textures:
                self._draw_wall_column(
                    x, depth, wall_height,
                    self.wall_textures[wall_id], offset,
                )

    def _draw_background(self, angle: float) -> None:
        """Рисует пол и бесшовно прокручивает небо при повороте."""
        sky_offset = int(angle / math.tau * self.width) % self.width
        self.screen.fill(self.FLOOR)
        self.screen.blit(self.sky, (-sky_offset, 0))
        self.screen.blit(self.sky, (self.width - sky_offset, 0))

    def _draw_wall_column(
        self,
        x: int,
        depth: float,
        wall_height: float,
        texture: pygame.Surface,
        offset: float,
    ) -> None:
        """Вырезает вертикальную полосу текстуры и растягивает её на экран."""
        texture_width, texture_height = texture.get_size()
        texture_x = min(texture_width - 1, int(offset * texture_width))
        full_height = max(1, round(wall_height))
        visible_height = min(full_height, self.height)
        crop_height = max(1, round(texture_height * visible_height / full_height))
        texture_y = (texture_height - crop_height) // 2

        strip = texture.subsurface(
            (texture_x, texture_y, 1, crop_height)
        )
        column = pygame.transform.scale(strip, (1, visible_height))

        brightness = max(0, min(255, round(255 / (1 + 0.18 * depth))))
        column.fill(
            (brightness, brightness, brightness),
            special_flags=pygame.BLEND_RGB_MULT,
        )

        top = (self.height - visible_height) // 2
        self.screen.blit(column, (x, top))

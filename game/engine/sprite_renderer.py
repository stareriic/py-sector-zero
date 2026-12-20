import math

import pygame

from ..entities.enemy import Enemy
from ..entities.player import Player
from .raycasting import Raycaster


class SpriteRenderer:
    """Проецирует спрайты и скрывает участки, перекрытые стенами."""

    def __init__(self, screen: pygame.Surface, raycaster: Raycaster) -> None:
        self.screen = screen
        self.raycaster = raycaster

    def project_sprite(self, player: Player, enemy: Enemy) -> tuple[float, pygame.Rect] | None:
        """Возвращает глубину перед камерой и прямоугольник на экране."""
        dx, dy = enemy.x - player.x, enemy.y - player.y
        angle = math.atan2(dy, dx) - player.angle
        angle = (angle + math.pi) % math.tau - math.pi
        depth = math.hypot(dx, dy) * math.cos(angle)
        if depth < 0.01:
            return None

        width, height = self.screen.get_size()
        center_x = width / 2 + angle / self.raycaster.delta_angle
        pixels_per_cell = self.raycaster.screen_distance / depth
        center_y = height / 2 + enemy.vertical_shift * pixels_per_cell
        sprite_height = max(1, round(enemy.scale * pixels_per_cell))
        w, h = enemy.image.get_size()
        rect = pygame.Rect(0, 0, max(1, round(sprite_height * w / h)), sprite_height)
        rect.center = round(center_x), round(center_y)
        if not rect.colliderect(self.screen.get_rect()):
            return None
        return depth, rect

    def draw(self, player: Player, enemies: list[Enemy]) -> None:
        """Рисует дальних противников первыми, затем ближних."""
        visible = []
        for enemy in enemies:
            projection = self.project_sprite(player, enemy)
            if projection is not None:
                depth, rect = projection
                visible.append((depth, rect, enemy.image))

        visible.sort(key=lambda item: item[0], reverse=True)
        for depth, rect, image in visible:
            self._draw_visible_parts(depth, rect, image)

    def _draw_visible_parts(self, depth: float, rect: pygame.Rect, image: pygame.Surface) -> None:
        """Сравнивает глубину каждого столбца с ближайшей стеной на том же луче."""
        rays = self.raycaster.ray_casting_result
        clip = rect.clip(self.screen.get_rect())
        x = clip.left
        while x < clip.right:
            if rays[x][0] <= depth:
                x += 1
                continue
            start = x
            while x < clip.right and rays[x][0] > depth:
                x += 1
            w, h = image.get_size()
            left = (start - rect.left) * w // rect.width
            right = math.ceil((x - rect.left) * w / rect.width)
            top = (clip.top - rect.top) * h // rect.height
            bottom = math.ceil((clip.bottom - rect.top) * h / rect.height)
            part = image.subsurface((left, top, right - left, bottom - top))
            scaled = pygame.transform.scale(part, (x - start, clip.height))
            self.screen.blit(scaled, (start, clip.top))

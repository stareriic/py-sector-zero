import pygame

from .config import Config
from .entities.enemy_manager import EnemyManager
from .entities.player import Player
from .engine.raycasting import Raycaster
from .engine.renderer import Renderer
from .engine.sprite_renderer import SpriteRenderer
from .weapons.weapon import Weapon
from .world.loader import load_level
from .world.map import Map


class Game:
    """Управление окном"""
    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()

        level_id = self.config.get_int("gameplay", "default_level")
        self.level_data = load_level(level_id)
        self.map = Map(self.level_data["map"])

        pygame.init()

        width = self.config.get_int("window", "width")
        height = self.config.get_int("window", "height")
        fullscreen = self.config.get_bool("window", "fullscreen")

        flags = pygame.FULLSCREEN if fullscreen else 0
        self.screen = pygame.display.set_mode((width, height), flags)
        self.clock = pygame.time.Clock()
        self.player = Player(self, self.level_data["player"])
        self.raycaster = Raycaster(self)
        self.renderer = Renderer(self.screen)
        self.enemy_manager = EnemyManager(self.map, self.level_data.get("enemies", []))
        self.sprite_renderer = SpriteRenderer(self.screen, self.raycaster)
        self.weapon = Weapon(self)
        self.show_map = False
        self.focused = True
        self.running = False
        self.delta_time = 0.0

        title = self.config.get("window", "title") if self.config.config.has_option("window", "title") else "Sector Zero"
        pygame.display.set_caption(title)

    def _capture_mouse(self, active: bool) -> None:
        """Освобождает курсор вне окна и сбрасывает накопленное смещение."""
        self.focused = active
        pygame.event.set_grab(active)
        pygame.mouse.set_visible(not active)
        pygame.mouse.get_rel()

    def check_events(self) -> None:
        """Обрабатывает события окна, клавиатуры и мыши."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.WINDOWFOCUSLOST:
                self._capture_mouse(False)
            elif event.type == pygame.WINDOWFOCUSGAINED:
                self._capture_mouse(True)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                self.show_map = not self.show_map
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.focused and not self.show_map:
                    self.weapon.fire()

    def update(self) -> None:
        if self.focused:
            self.player.update()
            self.enemy_manager.update(self.delta_time, self.player, self.raycaster)
        self.raycaster.update()

    def draw(self) -> None:
        """F3 переключает вид от первого лица на отладочную карту."""
        if self.show_map:
            self.screen.fill("black")
            self.map.draw(self.screen)
            self.raycaster.draw_debug()
            self.enemy_manager.draw_debug(self.screen)
            self.player.draw()
        else:
            self.renderer.draw(
                self.raycaster.ray_casting_result,
                self.player.angle,
            )
            self.sprite_renderer.draw(self.player, self.enemy_manager.enemies)
            self.weapon.draw()
        pygame.display.flip()

    def run(self) -> None:
        self.running = True
        fps = self.config.get_int("window", "fps")

        try:
            self._capture_mouse(pygame.key.get_focused())
            while self.running:
                self.delta_time = min(self.clock.tick(fps) / 1000, 0.1)
                # Время предыдущего кадра не должно сокращать новый выстрел.
                if self.focused:
                    self.weapon.update()
                self.check_events()
                if self.running:
                    self.update()
                    self.draw()
        finally:
            self._capture_mouse(False)
            pygame.quit()

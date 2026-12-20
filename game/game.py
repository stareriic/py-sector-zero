import pygame

from .config import Config
from .entities.player import Player
from .engine.raycasting import Raycaster
from .world.loader import load_level
from .world.map import Map


class Game:
    """Управление окном и главным циклом игры."""
    def __init__(self, config: Config | None = None) -> None:
        self.config = config or Config()

        level_id = self.config.get_int("gameplay", "default_level")
        self.level_data = load_level(level_id)
        self.map = Map(self.level_data["map"])
        self.player = Player(self, self.level_data["player"])

        pygame.init()

        width = self.config.get_int("window", "width")
        height = self.config.get_int("window", "height")
        fullscreen = self.config.get_bool("window", "fullscreen")

        flags = pygame.FULLSCREEN if fullscreen else 0
        self.screen = pygame.display.set_mode((width, height), flags)
        self.clock = pygame.time.Clock()
        self.raycaster = Raycaster(self)
        self.running = False
        self.delta_time = 0.0

        title = self.config.get("window", "title") if self.config.config.has_option("window", "title") else "Sector Zero"
        pygame.display.set_caption(title)

    def check_events(self) -> None:
        """Обрабатывает события окна и клавиатуры."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                self.running = False

    def update(self) -> None:
        self.player.update()
        self.raycaster.update()

    def draw(self) -> None:
        """Чистка экрана и вывод текущий кадр."""
        self.screen.fill("black")
        self.map.draw(self.screen)
        self.raycaster.draw_debug()
        self.player.draw()
        pygame.display.flip()

    def run(self) -> None:
        self.running = True
        fps = self.config.get_int("window", "fps")

        try:
            while self.running:
                self.delta_time = self.clock.tick(fps) / 1000
                self.check_events()
                if self.running:
                    self.update()
                    self.draw()
        finally:
            pygame.quit()

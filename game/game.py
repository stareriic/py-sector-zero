import logging
import math
from datetime import datetime

import pygame

from .config import Config
from .engine.audio import AudioManager
from .storage.results import save_result
from .ui.hud import HUD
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

        self.level_id = self.config.get_int("gameplay", "default_level")
        self.level_data = load_level(self.level_id)
        self.map = Map(self.level_data["map"])

        pygame.init()

        width = self.config.get_int("window", "width")
        height = self.config.get_int("window", "height")
        fullscreen = self.config.get_bool("window", "fullscreen")

        flags = pygame.FULLSCREEN if fullscreen else 0
        self.screen = pygame.display.set_mode((width, height), flags)
        self.clock = pygame.time.Clock()
        self.renderer = Renderer(self.screen)
        self.audio = AudioManager(self.config)
        self.hud = HUD(self.screen)
        exit_point = self.level_data['exit']
        self.exit_cell = math.floor(exit_point['x']), math.floor(exit_point['y'])
        if self.map.is_wall(*self.exit_cell):
            raise ValueError('Выход должен находиться в свободной клетке')
        self.attempt = 0
        self._reset_level()
        self.focused = True
        self.running = False
        self.delta_time = 0.0

        title = self.config.get("window", "title") if self.config.config.has_option("window", "title") else "Sector Zero"
        pygame.display.set_caption(title)

    def _reset_level(self) -> None:
        """Начинает новую попытку без пересоздания окна и аудиосистемы."""
        self.attempt += 1
        self.elapsed = 0.0
        self.outcome = None
        self.saved = False
        self.hud.flash = 0.0
        self.show_map = False
        self.player = Player(self, self.level_data['player'])
        self.raycaster = Raycaster(self)
        self.enemy_manager = EnemyManager(self.map, self.level_data.get('enemies', []))
        self.sprite_renderer = SpriteRenderer(self.screen, self.raycaster)
        self.weapon = Weapon(self)

    def _finish(self, outcome: str) -> None:
        """Сохраняет результат один раз при переходе в конечное состояние."""
        if self.outcome is not None:
            return
        self.outcome = outcome
        result = {
            'datetime': datetime.now().astimezone().isoformat(timespec='seconds'),
            'player': self.config.get('gameplay', 'default_player'),
            'difficulty': self.config.get('gameplay', 'default_difficulty'),
            'level': self.level_id,
            'attempt': self.attempt,
            'duration_seconds': round(self.elapsed, 2),
            'health': self.player.health,
            'outcome': outcome,
            'victory': outcome == 'victory',
        }
        try:
            save_result(result)
            self.saved = True
        except (OSError, ValueError) as error:
            logging.error('Не удалось сохранить результат: %s', error)
        self._capture_mouse(self.focused)

    def _capture_mouse(self, active: bool) -> None:
        """Освобождает курсор вне окна и сбрасывает накопленное смещение."""
        self.focused = active
        capture = active and self.outcome is None
        pygame.event.set_grab(capture)
        pygame.mouse.set_visible(not capture)
        self.audio.set_paused(not active)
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
            elif self.outcome is not None:
                if self.focused and event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                    self._reset_level()
                    self._capture_mouse(True)
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_F3:
                self.show_map = not self.show_map
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.focused and not self.show_map and self.weapon.fire():
                    self.audio.play(self.weapon.name)
                    target = self.enemy_manager.handle_shot(
                        self.player, self.raycaster, self.weapon.damage
                    )
                    if target is not None:
                        self.audio.play('npc_pain' if target.is_alive else 'npc_death')

    def update(self) -> None:
        if self.outcome is not None:
            return
        if self.focused:
            self.elapsed += self.delta_time
            self.hud.flash = max(0.0, self.hud.flash - self.delta_time)
            self.player.update()
            health = self.player.health
            attacks = self.enemy_manager.update(self.delta_time, self.player, self.raycaster)
            if attacks:
                self.audio.play('npc_attack')
            if self.player.health < health:
                self.audio.play('player_pain')
                self.hud.flash = self.hud.FLASH_TIME
            if not self.player.is_alive:
                self._finish('defeat')
            elif self.player.map_pos == self.exit_cell:
                self._finish('victory')
        self.raycaster.update()

    def draw(self) -> None:
        """F3 переключает вид от первого лица на отладочную карту."""
        if self.outcome is not None:
            self.hud.draw_end(self.outcome, self.saved)
            pygame.display.flip()
            return
        if self.show_map:
            self.screen.fill("black")
            self.map.draw(self.screen)
            self.raycaster.draw_debug()
            self.hud.draw_exit(self.map.tile_size(self.screen), self.exit_cell)
            self.enemy_manager.draw_debug(self.screen)
            self.player.draw()
        else:
            self.renderer.draw(
                self.raycaster.ray_casting_result,
                self.player.angle,
            )
            self.sprite_renderer.draw(self.player, self.enemy_manager.enemies)
            self.weapon.draw()
        self.hud.draw(self.player, self.show_map)
        if not self.show_map:
            self.hud.draw_crosshair()
        pygame.display.flip()

    def run(self) -> None:
        self.running = True
        fps = self.config.get_int("window", "fps")

        try:
            self.audio.play_music()
            self._capture_mouse(pygame.key.get_focused())
            while self.running:
                self.delta_time = min(self.clock.tick(fps) / 1000, 0.1)
                if self.focused and self.outcome is None:
                    self.weapon.update()
                self.check_events()
                if self.running:
                    self.update()
                    self.draw()
        finally:
            if self.outcome is None and not self.running:
                self._finish('quit')
            self._capture_mouse(False)
            self.audio.stop()
            pygame.quit()

import logging

import pygame

from ..path import SOUNDS_DIR


class AudioManager:
    """Музыка и эффекты с уровнями громкости из конфига ini."""

    def __init__(self, config) -> None:
        self.effects = {}
        self.music_loaded = False
        self.enabled = not config.get_bool('audio', 'mute') and bool(pygame.mixer.get_init())
        if not self.enabled:
            return
        master = config.get_float('audio', 'master_volume') / 100
        volume = master * config.get_float('audio', 'effects_volume') / 100
        for name in ('shotgun', 'npc_attack', 'player_pain'):
            try:
                sound = pygame.mixer.Sound(SOUNDS_DIR / f'{name}.wav')
                sound.set_volume(volume * (0.2 if name == 'npc_attack' else 1))
                self.effects[name] = sound
            except (OSError, pygame.error) as error:
                logging.warning('Не загружен %s: %s', name, error)
        try:
            pygame.mixer.music.load(SOUNDS_DIR / 'theme.mp3')
            pygame.mixer.music.set_volume(master * config.get_float('audio', 'music_volume') / 100)
            self.music_loaded = True
        except (OSError, pygame.error) as error:
            logging.warning('Музыка недоступна: %s', error)

    def play(self, name: str) -> None:
        if name in self.effects:
            self.effects[name].play()

    def play_music(self) -> None:
        if self.music_loaded:
            pygame.mixer.music.play(-1)

    def set_paused(self, paused: bool) -> None:
        if not self.enabled:
            return
        if paused:
            pygame.mixer.pause()
            pygame.mixer.music.pause()
        else:
            pygame.mixer.unpause()
            pygame.mixer.music.unpause()

    def stop(self) -> None:
        if self.enabled:
            pygame.mixer.music.stop()
            pygame.mixer.stop()

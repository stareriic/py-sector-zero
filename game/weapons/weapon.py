import json

from ..engine.animation import Animation
from ..path import SPRITES_DIR, WEAPONS_FILE


class Weapon:
    """Оружие в ручках.0 — покой, остальные — выстрел."""

    def __init__(self, game, name: str = "shotgun") -> None:
        self.game = game
        self.name = name
        stats = self._load_stats(name)
        self.damage = stats["damage"]
        directory = SPRITES_DIR / stats["sprite_directory"]
        self.animation = Animation(directory, stats["animation_time"], stats["scale"])

    @staticmethod
    def _load_stats(name: str) -> dict:
        """Читает характеристики выбранного оружия из weapons.json."""
        with WEAPONS_FILE.open(encoding="utf-8") as file:
            weapons = json.load(file)
        stats = weapons.get(name) if isinstance(weapons, dict) else None
        return stats

    @property
    def ready(self) -> bool:
        """Можно ли начать новый выстрел?"""
        return self.game.player.is_alive and not self.animation.playing

    def fire(self) -> bool:
        """Запускает один выстрел без повторного показа кадра покоя."""
        if not self.ready:
            return False
        self.animation.play(start_frame=1)
        return True

    def update(self) -> None:
        self.animation.update(self.game.delta_time)

    def draw(self) -> None:
        """Закрепляет кадры разного размера по центру нижнего края окна."""
        screen = self.game.screen
        image = self.animation.image
        position = image.get_rect(midbottom=screen.get_rect().midbottom)
        screen.blit(image, position)

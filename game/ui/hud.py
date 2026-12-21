import pygame

from ..path import TEXTURES_DIR


class HUD:
    """Хотбар"""

    FLASH_TIME = 0.35
    EXIT_COLOR = (75, 234, 211)

    def __init__(self, screen: pygame.Surface) -> None:
        self.screen = screen
        w, h = screen.get_size()
        self.font = pygame.font.Font(None, max(16, min(w // 27, h // 23)))
        self.panel = pygame.Surface((w, self.font.get_linesize() * 2), pygame.SRCALPHA)
        self.panel.fill((8, 14, 21, 220))
        scenes = TEXTURES_DIR / 'scenes'
        self.blood = pygame.transform.scale(
            pygame.image.load(scenes / 'blood.png').convert_alpha(), (w, h)
        )
        self.endings = {
            name: pygame.transform.scale(pygame.image.load(scenes / file).convert(), (w, h))
            for name, file in [('victory', 'win.JPG'), ('defeat', 'end.JPG')]
        }
        self.flash = 0.0

    def draw(self, player, show_map: bool) -> None:
        if self.flash > 0:
            self.blood.set_alpha(round(220 * self.flash / self.FLASH_TIME))
            self.screen.blit(self.blood, (0, 0))
        w, h = self.panel.get_size()
        self.screen.blit(self.panel, (0, 0))
        color = (255, 97, 83) if player.health <= player.max_health * 0.3 else (95, 232, 173)
        label = self.font.render(f'HP  {player.health} / {player.max_health}', True, color)
        self.screen.blit(label, label.get_rect(midleft=(h // 3, h // 2)))
        bar = pygame.Rect(label.get_width() + h // 2, h * 2 // 5, w // 6, h // 5)
        pygame.draw.rect(self.screen, (58, 67, 78), bar)
        bar.width = round(bar.width * player.health / player.max_health)
        pygame.draw.rect(self.screen, color, bar)
        hint = 'EXIT  /  F3: VIEW' if show_map else 'FIND EXIT  /  F3: MAP'
        text = self.font.render(hint, True, self.EXIT_COLOR)
        self.screen.blit(text, text.get_rect(midright=(w - h // 3, h // 2)))

    def draw_exit(self, size: int, cell: tuple[int, int]) -> None:
        x, y = cell
        rect = pygame.Rect(x * size, y * size, size, size)
        pygame.draw.rect(self.screen, self.EXIT_COLOR, rect, max(1, size // 14))
        label = self.font.render('EXIT', True, self.EXIT_COLOR)
        if label.get_width() < size:
            self.screen.blit(label, label.get_rect(center=rect.center))

    def draw_crosshair(self) -> None:
        """Контрастный прицел с открытым центром."""
        x, y = self.screen.get_rect().center
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            start = x + dx * 4, y + dy * 4
            end = x + dx * 11, y + dy * 11
            pygame.draw.line(self.screen, 'black', start, end, 3)
            pygame.draw.line(self.screen, 'white', start, end, 1)

    def draw_end(self, outcome: str, saved: bool) -> None:
        self.screen.blit(self.endings[outcome], (0, 0))
        rect = self.panel.get_rect(midbottom=self.screen.get_rect().midbottom)
        self.screen.blit(self.panel, rect)
        title = 'VICTORY' if outcome == 'victory' else 'GAME OVER'
        if not saved:
            title += ' / SAVE FAILED'
        label = self.font.render(f'{title}    ENTER: RETRY    ESC: EXIT', True, 'white')
        self.screen.blit(label, label.get_rect(center=rect.center))

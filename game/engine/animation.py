import math
from pathlib import Path

import pygame


class Animation:
    """Проигрывает пронумерованные кадры."""

    def __init__(
        self, directory: Path, frame_time: float, scale: float = 1.0, loop: bool = False) -> None:

        self.frames = self._load_frames(directory, scale)
        self.frame_time = frame_time
        self.loop = loop
        self.stop()

    @staticmethod
    def _load_frames(directory: Path, scale: float) -> list[pygame.Surface]:
        """Загружает PNG с прозрачностью в порядке номеров, а не имён."""
        paths = sorted(
            (p for p in directory.glob("*.png") if p.stem.isdecimal()),
            key=lambda p: int(p.stem),
        )

        frames = []
        for path in paths:
            image = pygame.image.load(path).convert_alpha()
            if scale != 1.0:
                image = pygame.transform.smoothscale_by(image, scale)
            frames.append(image)
        return frames

    def play(self, start_frame: int = 0) -> None:
        """Начинает воспроизведение с указанного кадра."""
        self.frame_index = start_frame
        self.timer = 0.0
        self.playing = True

    def stop(self) -> None:
        """Возвращает анимацию к исходному изображению."""
        self.playing = False
        self.frame_index = 0
        self.timer = 0.0

    def update(self, delta_time: float) -> None:
        """Учитывает все прошедшие интервалы, сохраняя остаток времени."""
        if not self.playing:
            return
        self.timer += delta_time
        steps = int(self.timer / self.frame_time + 1e-10)
        if not steps:
            return
        self.timer = max(0.0, self.timer - steps * self.frame_time)
        self.frame_index += steps
        if self.frame_index >= len(self.frames):
            if self.loop:
                self.frame_index %= len(self.frames)
            else:
                self.stop()

    @property
    def image(self) -> pygame.Surface:
        """Текущий кадр для отрисовки."""
        return self.frames[self.frame_index]

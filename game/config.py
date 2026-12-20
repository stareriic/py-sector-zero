from configparser import ConfigParser
from pathlib import Path

from .path import SETTINGS_FILE


class Config:
    """Загрузчик настроек игры."""

    def __init__(self, path: Path = SETTINGS_FILE) -> None:
        self.config = ConfigParser(interpolation=None)

        with path.open("r", encoding="utf-8") as file:
            self.config.read_file(file)

        self._validate()

    def _require(self, section: str, key: str) -> None:
        if not self.config.has_section(section):
            raise ValueError(f"В settings.ini отсутствует раздел [{section}]")
        if not self.config.has_option(section, key):
            raise ValueError(f"В разделе [{section}] отсутствует параметр {key}")

    def _validate(self) -> None:
        """Проверяет settings.ini на возможные ошибки."""
        # ------------------- window ----------------------------------
        if self.get_int("window", "width") <= 0:
            raise ValueError("Некорректная ширина окна")

        if self.get_int("window", "height") <= 0:
            raise ValueError("Некорректная высота окна")

        if self.get_int("window", "fps") <= 0:
            raise ValueError("Некорректное значение FPS")

        if self.get("window", "fullscreen").lower() not in self.config.BOOLEAN_STATES:
            raise ValueError("Некорректное значение полноэкранного режима")

        # ------------------- graphics --------------------------------
        if not 0 < self.get_float("graphics", "fov") < 180:
            raise ValueError("Некорректный угол обзора")

        if self.get("graphics", "show_fps").lower() not in self.config.BOOLEAN_STATES:
            raise ValueError("Некорректное значение отображения FPS")

        # ------------------- controls --------------------------------
        if not 0 < self.get_float("controls", "mouse_sensitivity") < 1:
            raise ValueError("Некорректная чувствительность мыши")

        named_keys = {"escape", "space", "enter", "return", "tab", "backspace",
                      "up", "down", "left", "right", "left shift", "right shift",
                      "left ctrl", "right ctrl", "left alt", "right alt"}

        key = self.get("controls", "move_forward")
        if not (len(key) == 1 and key.isprintable() and not key.isspace()) and key.lower() not in named_keys:
            raise ValueError("Некорректно задана клавиша движения вперёд")

        key = self.get("controls", "move_backward")
        if not (len(key) == 1 and key.isprintable() and not key.isspace()) and key.lower() not in named_keys:
            raise ValueError("Некорректно задана клавиша движения назад")

        key = self.get("controls", "move_left")
        if not (len(key) == 1 and key.isprintable() and not key.isspace()) and key.lower() not in named_keys:
            raise ValueError("Некорректно задана клавиша движения влево")

        key = self.get("controls", "move_right")
        if not (len(key) == 1 and key.isprintable() and not key.isspace()) and key.lower() not in named_keys:
            raise ValueError("Некорректно задана клавиша движения вправо")

        key = self.get("controls", "interact")
        if not (len(key) == 1 and key.isprintable() and not key.isspace()) and key.lower() not in named_keys:
            raise ValueError("Некорректно задана клавиша взаимодействия")

        key = self.get("controls", "reload")
        if not (len(key) == 1 and key.isprintable() and not key.isspace()) and key.lower() not in named_keys:
            raise ValueError("Некорректно задана клавиша перезарядки")

        key = self.get("controls", "pause")
        if not (len(key) == 1 and key.isprintable() and not key.isspace()) and key.lower() not in named_keys:
            raise ValueError("Некорректно задана клавиша паузы")

        # ------------------- audio -----------------------------------
        if not 0 <= self.get_float("audio", "master_volume") <= 100:
            raise ValueError("Некорректная общая громкость")

        if not 0 <= self.get_float("audio", "music_volume") <= 100:
            raise ValueError("Некорректная громкость музыки")

        if not 0 <= self.get_float("audio", "effects_volume") <= 100:
            raise ValueError("Некорректная громкость звуковых эффектов")

        if self.get("audio", "mute").lower() not in self.config.BOOLEAN_STATES:
            raise ValueError("Некорректное значение отключения звука")

        # ------------------- gameplay --------------------------------
        if not self.get("gameplay", "default_player").strip():
            raise ValueError("Некорректно задано имя игрока")

        if self.get("gameplay", "default_difficulty") not in ("easy", "normal", "hard"):
            raise ValueError("Некорректная сложность: выберите easy, normal или hard")

        if self.get_int("gameplay", "default_level") <= 0:
            raise ValueError("Некорректно выбран уровень")

        # ------------------- debug -----------------------------------
        if self.get("debug", "enabled").lower() not in self.config.BOOLEAN_STATES:
            raise ValueError("Некорректное значение режима отладки")

    def get(self, section: str, key: str) -> str:
        self._require(section, key)
        return self.config.get(section, key)

    def get_int(self, section: str, key: str) -> int:
        self._require(section, key)
        try:
            return self.config.getint(section, key)
        except ValueError:
            raise ValueError(f"[{section}] {key}: ожидается целое число") from None

    def get_float(self, section: str, key: str) -> float:
        self._require(section, key)
        try:
            return self.config.getfloat(section, key)
        except ValueError:
            raise ValueError(f"[{section}] {key}: ожидается число") from None

    def get_bool(self, section: str, key: str) -> bool:
        self._require(section, key)
        return self.config.getboolean(section, key)

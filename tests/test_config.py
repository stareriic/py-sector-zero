from collections.abc import Callable
from configparser import ConfigParser
from pathlib import Path

import pytest

from game.config import Config

Factory = Callable[[], Config]


# ------------------- Проверка знгчений --------------------------------
@pytest.mark.parametrize("section, key, value, message", [
    ("window", "width", "0", "ширина окна"),
    ("window", "width", "-1", "ширина окна"),
    ("window", "width", "abc", "width: ожидается целое число"),
    ("window", "height", "-1", "высота окна"),
    ("window", "fps", "0", "значение FPS"),
    ("window", "fullscreen", "maybe", "полноэкранного режима"),
    ("graphics", "fov", "0", "угол обзора"),
    ("graphics", "fov", "180", "угол обзора"),
    ("graphics", "fov", "abc", "fov: ожидается число"),
    ("graphics", "show_fps", "2", "отображения FPS"),
    ("controls", "mouse_sensitivity", "0", "чувствительность мыши"),
    ("controls", "mouse_sensitivity", "1", "чувствительность мыши"),
    ("controls", "move_forward", "WW", "движения вперёд"),
    ("controls", "move_backward", "", "движения назад"),
    ("controls", "move_left", "", "движения влево"),
    ("controls", "move_right", "", "движения вправо"),
    ("controls", "interact", "", "взаимодействия"),
    ("controls", "reload", "", "перезарядки"),
    ("controls", "pause", "unknown", "паузы"),
    ("audio", "master_volume", "101", "общая громкость"),
    ("audio", "music_volume", "-1", "громкость музыки"),
    ("audio", "effects_volume", "101", "громкость звуковых эффектов"),
    ("audio", "mute", "2", "отключения звука"),
    ("gameplay", "default_player", " ", "имя игрока"),
    ("gameplay", "default_difficulty", "unknown", "сложность"),
    ("gameplay", "default_level", "0", "выбран уровень"),
    ("debug", "enabled", "2", "режима отладки"),
])
def test_invalid_setting(ini: ConfigParser, config_factory: Factory,
                         section: str, key: str, value: str, message: str) -> None:
    ini[section][key] = value
    with pytest.raises(ValueError, match=message):
        config_factory()

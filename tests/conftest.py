from collections.abc import Callable
from configparser import ConfigParser
from pathlib import Path

import pytest

from game.config import Config


@pytest.fixture
def ini() -> ConfigParser:
    """Этой функцией каждый тест подгружает файлы"""
    sample = Path(__file__).parent / "fixtures" / "valid.ini"
    parser = ConfigParser(interpolation=None)
    parser.read_string(sample.read_text(encoding="utf-8"))
    return parser


@pytest.fixture
def config_factory(ini: ConfigParser, tmp_path: Path) -> Callable[[], Config]:
    """Временные значения конфигурации записываются в settings.ini в каталоге %TEMP%"""
    def load() -> Config:
        path = tmp_path / "settings.ini"
        with path.open("w", encoding="utf-8") as file:
            ini.write(file)
        return Config(path)

    return load

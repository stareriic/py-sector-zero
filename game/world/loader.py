import json

from ..path import LEVELS_DIR


def load_level(level_id: int) -> dict:
    """Загружает уровень по номеру и проверяет наличие карты."""
    if type(level_id) is not int or level_id <= 0:
        raise ValueError("Ошибка, такой номер быть не может. Только положительные целые.")

    path = LEVELS_DIR / f"level_{level_id:02d}.json"
    with path.open(encoding="utf-8") as file:
        data = json.load(file)

    if not isinstance(data, dict) or "map" not in data:
        raise ValueError(f"В {path.name} отсутствует поле map")

    return data

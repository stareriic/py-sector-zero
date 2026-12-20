import json
from tempfile import NamedTemporaryFile
from pathlib import Path

from ..path import RESULTS_DIR


def save_result(result: dict) -> None:
    """Добавляет попытку, заменяя файл только после успешной записи."""
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    path = RESULTS_DIR / 'results.json'
    history = json.loads(path.read_text(encoding='utf-8')) if path.exists() else []
    if not isinstance(history, list):
        raise ValueError('В results.json ожидается список результатов')
    history.append(result)
    with NamedTemporaryFile('w', dir=RESULTS_DIR, delete=False, encoding='utf-8') as file:
        temp = Path(file.name)
    try:
        temp.write_text(json.dumps(history, indent=4, ensure_ascii=False) + '\n', encoding='utf-8')
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)

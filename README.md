# Sector Zero

**English** | [Русский](README.ru_RU.md)

A small first-person shooter written in Python using `pygame-ce`.

## Features

- Raycasting-based first-person rendering
- Configurable player, enemy, weapon, level, window, and audio settings
- Player health, HUD, sound effects, and music
- Debug map toggled with `F3`
- Automatic saving of results after victory or defeat

## Requirements

- Python 3.10+
- `pygame-ce`

## Getting Started

```bash
git clone https://github.com/stareriic/py-sector-zero.git
cd py-sector-zero
python -m venv .venv
source .venv/bin/activate       # Windows (cmd): .venv\Scripts\activate.bat
pip install -r requirements.txt
python main.py
```

## Controls

- `W` / `S` — move forward / backward
- `A` / `D` — strafe left / right
- Mouse — look around
- Left mouse button — shoot
- `F3` — toggle the debug map
- `Escape` — quit the game
- `Enter` — restart after a run ends

## Configuration

Game and display settings are in `configs/settings.ini`. Player, enemy, and weapon data are stored in JSON files in the `configs/` directory.

## Project Status

This is a small lab project. Suggestions and bug reports are welcome.

## License

Apache License 2.0. See [`LICENSE`](LICENSE) for details.

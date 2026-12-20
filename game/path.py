from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parent.parent

CONFIG_DIR = ROOT_DIR / "configs"
ASSETS_DIR = ROOT_DIR / "assets"
DATA_DIR = ROOT_DIR / "data"
RESULTS_DIR = ROOT_DIR / "results"

SETTINGS_FILE = CONFIG_DIR / "settings.ini"
PLAYER_FILE = CONFIG_DIR / "player.json"
WEAPONS_FILE = CONFIG_DIR / "weapons.json"
ENEMIES_FILE = CONFIG_DIR / "enemies.json"
DIFFICULTY_FILE = CONFIG_DIR / "difficulty.json"

LEVELS_DIR = DATA_DIR / "levels"

TEXTURES_DIR = ASSETS_DIR / "textures"
SPRITES_DIR = ASSETS_DIR / "sprites"
SOUNDS_DIR = ASSETS_DIR / "sounds"
MUSIC_DIR = ASSETS_DIR / "music"
FONTS_DIR = ASSETS_DIR / "fonts"
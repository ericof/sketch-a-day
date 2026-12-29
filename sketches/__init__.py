from pathlib import Path


__version__ = "20270101.1"

ROOT_DIR = Path(__file__).parent
TEMPLATES_DIR = ROOT_DIR / "_template"
DAILY_DIR = ROOT_DIR / "daily"
RESOURCES_DIR = ROOT_DIR / "_resources"
CACHE_DIR = ROOT_DIR.parent / "cache"

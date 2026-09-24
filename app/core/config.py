import os
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2] # find the root of the project by going up two directories from this file's location


def get_restaurants_path() -> Path:
    configured_path = os.getenv("RESTAURANTS_DATA_PATH") 
    if configured_path:
        return Path(configured_path).expanduser().resolve()

    return PROJECT_ROOT / "data" / "restaurants.json"
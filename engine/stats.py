import json
import logging
import os
import tempfile
from typing import Literal

logger = logging.getLogger(__name__)

DEFAULTS = {
    "total": 0, "wins": 0, "draws": 0, "losses": 0,
    "current_streak": 0, "streak_type": "none",
    "total_playtime_minutes": 0,
}

_RESULT_KEY = {"win": "wins", "draw": "draws", "loss": "losses"}

class StatsManager:
    def __init__(self, path: str = "stats.json"):
        self.path = path
        if os.path.exists(path):
            self.stats = self._load()
        else:
            self.stats = dict(DEFAULTS)
            self._save()

    def _load(self) -> dict:
        try:
            with open(self.path) as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("stats.json root must be a JSON object")
            # Merge with defaults to handle schema additions (forward-compatibility)
            return {**DEFAULTS, **data}
        except Exception as e:
            logger.warning("Failed to load stats from %s: %s — using defaults", self.path, e)
            return dict(DEFAULTS)

    def record_result(self, result: Literal["win", "draw", "loss"]):
        if result not in _RESULT_KEY:
            raise ValueError(f"result must be one of {list(_RESULT_KEY)!r}, got {result!r}")
        self.stats["total"] += 1
        self.stats[_RESULT_KEY[result]] += 1
        if self.stats["streak_type"] == result:
            self.stats["current_streak"] += 1
        else:
            self.stats["streak_type"] = result
            self.stats["current_streak"] = 1
        self._save()

    def add_playtime(self, minutes: float):
        if minutes < 0:
            raise ValueError(f"minutes must be non-negative, got {minutes}")
        self.stats["total_playtime_minutes"] += minutes
        self._save()

    def _save(self):
        dir_name = os.path.dirname(os.path.abspath(self.path))
        with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, suffix=".tmp") as f:
            json.dump(self.stats, f, indent=2)
            tmp_path = f.name
        os.replace(tmp_path, self.path)

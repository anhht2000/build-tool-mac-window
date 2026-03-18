import json, os
from typing import Literal

DEFAULTS = {
    "total": 0, "wins": 0, "draws": 0, "losses": 0,
    "current_streak": 0, "streak_type": "none",
    "total_playtime_minutes": 0,
}

class StatsManager:
    def __init__(self, path: str = "stats.json"):
        self.path = path
        if os.path.exists(path):
            with open(path) as f:
                self.stats = json.load(f)
        else:
            self.stats = dict(DEFAULTS)
            self._save()

    def record_result(self, result: Literal["win", "draw", "loss"]):
        self.stats["total"] += 1
        key = {"win": "wins", "draw": "draws", "loss": "losses"}[result]
        self.stats[key] += 1
        if self.stats["streak_type"] == result:
            self.stats["current_streak"] += 1
        else:
            self.stats["streak_type"] = result
            self.stats["current_streak"] = 1
        self._save()

    def add_playtime(self, minutes: float):
        self.stats["total_playtime_minutes"] += minutes
        self._save()

    def _save(self):
        with open(self.path, "w") as f:
            json.dump(self.stats, f, indent=2)

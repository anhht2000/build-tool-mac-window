from dataclasses import dataclass, field, asdict
from typing import List, Optional
import json, os

@dataclass
class SchedulerConfig:
    enabled: bool = False
    time: str = "00:00"
    match_count: int = 10
    condition: str = "time"        # "time" | "match_count" | "both"
    action: str = "quit_game"      # "quit_game" | "shutdown" | "restart" | "sleep"

@dataclass
class TacticalRule:
    trigger: str = ""
    # Supported triggers:
    # score_losing, score_winning, score_drawing, score_equalised,
    # time_reached, halftime, extra_time_start, overtime_start (90+),
    # penalty_shootout, time_and_score,
    # session_match_n, session_streak_loss, session_streak_win,
    # match_start
    value: Optional[int] = None    # goal diff or match/streak count
    minute: Optional[int] = None   # for time-based triggers
    score: Optional[str] = None    # "losing"|"winning"|"drawing" for time_and_score
    formation: str = "A"

@dataclass
class BotConfig:
    formation: str = "A"
    scheduler: SchedulerConfig = field(default_factory=SchedulerConfig)
    tactical_rules: List[TacticalRule] = field(default_factory=list)
    detection_threshold: float = 0.8
    loop_interval_ms: int = 500

class ConfigManager:
    def __init__(self, path: str = "config.json"):
        self.path = path
        if os.path.exists(path):
            self.config = self._load()
        else:
            self.config = BotConfig()
            self.save()

    def _load(self) -> BotConfig:
        try:
            with open(self.path) as f:
                data = json.load(f)
            if not isinstance(data, dict):
                raise ValueError("config.json root must be a JSON object")
            sched = SchedulerConfig(**data.pop("scheduler", {}))
            rules = [TacticalRule(**r) for r in data.pop("tactical_rules", [])]
            return BotConfig(scheduler=sched, tactical_rules=rules, **data)
        except Exception as e:
            import logging
            logging.getLogger(__name__).warning(
                "Failed to load config from %s: %s — using defaults", self.path, e
            )
            return BotConfig()

    def save(self):
        import tempfile
        dir_name = os.path.dirname(os.path.abspath(self.path))
        with tempfile.NamedTemporaryFile("w", dir=dir_name, delete=False, suffix=".tmp") as f:
            json.dump(asdict(self.config), f, indent=2)
            tmp_path = f.name
        os.replace(tmp_path, self.path)

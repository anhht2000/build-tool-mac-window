import logging
import os
import platform
from datetime import datetime
from engine.config import SchedulerConfig

logger = logging.getLogger(__name__)


class SchedulerEngine:
    def __init__(self, config: SchedulerConfig):
        self.config = config
        self._triggered = False
        try:
            h, m = config.time.split(":")
            self._time_hm = (int(h), int(m))
        except (ValueError, AttributeError) as e:
            logger.warning("Invalid scheduler time %r: %s — defaulting to 00:00", config.time, e)
            self._time_hm = (0, 0)

    def should_trigger(self, matches_played: int, now: datetime = None) -> bool:
        if not self.config.enabled or self._triggered:
            return False
        if now is None:
            now = datetime.now()
        time_met = self._time_met(now)
        count_met = matches_played >= self.config.match_count
        if self.config.condition == "time":
            return time_met
        if self.config.condition == "match_count":
            return count_met
        if self.config.condition == "both":
            return time_met and count_met
        return False

    def _time_met(self, now: datetime) -> bool:
        return (now.hour, now.minute) >= self._time_hm

    def mark_triggered(self):
        self._triggered = True

    def reset(self):
        self._triggered = False

    def execute_action(self):
        action = self.config.action
        system = platform.system()
        if action == "quit_game":
            return  # handled by caller (BotEngine stops the loop)
        if action == "shutdown":
            if system == "Windows":
                os.system("shutdown /s /t 5")
            else:
                os.system("osascript -e 'tell app \"System Events\" to shut down'")
        elif action == "restart":
            if system == "Windows":
                os.system("shutdown /r /t 5")
            else:
                os.system("osascript -e 'tell app \"System Events\" to restart'")
        elif action == "sleep":
            if system == "Windows":
                os.system("rundll32.exe powrprof.dll,SetSuspendState 0,1,0")
            else:
                os.system("pmset sleepnow")
        else:
            logger.warning("Unknown scheduler action %r — no action taken", action)

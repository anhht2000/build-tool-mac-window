import logging
import threading
import time
from datetime import datetime
from engine.config import BotConfig
from engine.detector import GameStateDetector, GameState
from engine.executor import ActionExecutor
from engine.scheduler import SchedulerEngine
from engine.tactical import TacticalEngine, MatchContext
from engine.stats import StatsManager

logger = logging.getLogger(__name__)


class BotEngine:
    def __init__(self, config: BotConfig, stats: StatsManager = None):
        self.config = config
        self.stats = stats or StatsManager()
        self.detector = GameStateDetector(threshold=config.detection_threshold)
        self.executor = ActionExecutor(nofocus=True)
        self.scheduler = SchedulerEngine(config.scheduler)
        self.tactical = TacticalEngine(config.tactical_rules)
        self.running = False
        self._thread: threading.Thread = None
        self._matches_played = 0
        self._session_streak_loss = 0
        self._session_streak_win = 0
        self._current_state = GameState.UNKNOWN
        self._match_context = MatchContext()
        self.on_state_change = None   # callback(GameState)

    def start(self):
        if self.running:
            return
        self.running = True
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()

    def stop(self):
        self.running = False
        if (self._thread is not None
                and self._thread.is_alive()
                and self._thread is not threading.current_thread()):
            self._thread.join(timeout=1.0)

    def _loop(self):
        while self.running:
            try:
                self._tick()
            except Exception as e:
                logger.exception("Engine tick error: %s", e)
            time.sleep(self.config.loop_interval_ms / 1000)

    def _tick(self):
        state = self.detector.detect()
        if state != self._current_state:
            prev = self._current_state
            self._current_state = state
            if self.on_state_change:
                self.on_state_change(state)
            self._handle_transition(prev, state)

        if self.scheduler.should_trigger(self._matches_played, datetime.now()):
            self.scheduler.mark_triggered()
            self.scheduler.execute_action()
            self.stop()

    def _handle_transition(self, prev: GameState, new: GameState):
        if new == GameState.IN_MATCH:
            # Reset per-match rules and apply match_start formation
            formation = self.tactical.on_match_start()
            if formation:
                self.executor.change_formation(formation)
            # Do NOT call apply_tactical_evaluation here — context is stale from previous match
        elif new == GameState.RESULT:
            self._matches_played += 1
            self._update_session_streaks_from_stats()
            self.apply_tactical_evaluation()
        else:
            # For all other transitions (SEARCHING, IDLE, etc.), evaluate tactical rules
            self.apply_tactical_evaluation()

    def _update_session_streaks_from_stats(self):
        s = self.stats.stats
        if s["streak_type"] == "loss":
            self._session_streak_loss = s["current_streak"]
            self._session_streak_win = 0
        elif s["streak_type"] == "win":
            self._session_streak_win = s["current_streak"]
            self._session_streak_loss = 0
        else:
            # "draw" or "none" — reset both streaks
            self._session_streak_loss = 0
            self._session_streak_win = 0

    def apply_tactical_evaluation(self):
        self._match_context.session_match_n = self._matches_played
        self._match_context.session_streak_loss = self._session_streak_loss
        self._match_context.session_streak_win = self._session_streak_win
        formation = self.tactical.evaluate(self._match_context)
        if formation:
            logger.info("Tactical: switch to formation %s", formation)
            self.executor.change_formation(formation)

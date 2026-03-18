# tests/test_integration.py
import time
from unittest.mock import MagicMock
from engine.core import BotEngine
from engine.config import BotConfig, SchedulerConfig, TacticalRule
from engine.detector import GameState
from engine.tactical import TacticalEngine, MatchContext

def test_bot_stops_after_scheduler_triggers():
    cfg = BotConfig(
        loop_interval_ms=50,
        scheduler=SchedulerConfig(enabled=True, condition="match_count",
                                   match_count=0, action="quit_game"),
    )
    bot = BotEngine(cfg)
    bot.detector = MagicMock()
    bot.detector.detect.return_value = GameState.UNKNOWN
    bot.executor = MagicMock()
    bot.start()
    deadline = time.time() + 2.0
    while bot.running and time.time() < deadline:
        time.sleep(0.01)
    assert not bot.running, "bot did not stop within 2 seconds"

def test_tactical_formation_fires_end_to_end():
    rules = [TacticalRule(trigger="score_losing", value=1, formation="B")]
    eng = TacticalEngine(rules)
    assert eng.evaluate(MatchContext(score_diff=-1)) == "B"
    assert eng.evaluate(MatchContext(score_diff=-1)) is None  # fires only once

def test_match_start_resets_and_returns_formation():
    rules = [
        TacticalRule(trigger="score_losing", value=1, formation="B"),
        TacticalRule(trigger="match_start", formation="A"),
    ]
    eng = TacticalEngine(rules)
    eng.evaluate(MatchContext(score_diff=-1))
    formation = eng.on_match_start()
    assert formation == "A"
    assert eng.evaluate(MatchContext(score_diff=-1)) == "B"

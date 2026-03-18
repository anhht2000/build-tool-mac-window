import pytest
import time
from unittest.mock import MagicMock
from engine.core import BotEngine
from engine.detector import GameState
from engine.config import BotConfig, SchedulerConfig

def _fast_config(**sched_kwargs):
    """BotConfig with fast loop interval for tests."""
    cfg = BotConfig(loop_interval_ms=50)
    for k, v in sched_kwargs.items():
        setattr(cfg.scheduler, k, v)
    return cfg

@pytest.fixture
def engine():
    bot = BotEngine(_fast_config())
    bot.detector = MagicMock()
    bot.detector.detect.return_value = GameState.UNKNOWN
    bot.executor = MagicMock()
    bot.scheduler.should_trigger = MagicMock(return_value=False)
    return bot

def test_initial_state_is_stopped(engine):
    assert not engine.running

def test_start_sets_running(engine):
    engine.start()
    time.sleep(0.2)
    assert engine.running
    engine.stop()

def test_stop_clears_running(engine):
    engine.start()
    time.sleep(0.2)
    engine.stop()
    time.sleep(0.2)
    assert not engine.running

def test_scheduler_trigger_calls_execute_action(engine):
    engine.scheduler.should_trigger = MagicMock(return_value=True)
    engine.scheduler.execute_action = MagicMock()
    engine.start()
    try:
        time.sleep(0.3)
        engine.scheduler.execute_action.assert_called()
    finally:
        engine.stop()

def test_tactical_formation_change_called_on_evaluate(engine):
    from engine.config import TacticalRule
    from engine.tactical import MatchContext
    engine.tactical.rules = [TacticalRule(trigger="score_losing", value=1, formation="B")]
    engine._match_context = MatchContext(score_diff=-1)
    engine.apply_tactical_evaluation()
    engine.executor.change_formation.assert_called_once_with("B")

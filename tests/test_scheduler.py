from datetime import datetime
import pytest
from engine.scheduler import SchedulerEngine
from engine.config import SchedulerConfig

def _cfg(**kwargs):
    defaults = dict(enabled=True, time="14:00", match_count=5,
                    condition="time", action="quit_game")
    defaults.update(kwargs)
    return SchedulerConfig(**defaults)

def test_not_triggered_when_disabled():
    eng = SchedulerEngine(_cfg(enabled=False))
    assert not eng.should_trigger(matches_played=5, now=datetime(2026, 1, 1, 14, 0))

def test_time_trigger_fires_at_exact_time():
    eng = SchedulerEngine(_cfg(condition="time", time="14:00"))
    assert eng.should_trigger(matches_played=0, now=datetime(2026, 1, 1, 14, 0))

def test_time_trigger_does_not_fire_before():
    eng = SchedulerEngine(_cfg(condition="time", time="14:00"))
    assert not eng.should_trigger(matches_played=0, now=datetime(2026, 1, 1, 13, 59))

def test_match_count_trigger():
    eng = SchedulerEngine(_cfg(condition="match_count", match_count=3))
    assert not eng.should_trigger(matches_played=2, now=datetime(2026, 1, 1, 12, 0))
    assert eng.should_trigger(matches_played=3, now=datetime(2026, 1, 1, 12, 0))

def test_both_requires_both():
    eng = SchedulerEngine(_cfg(condition="both", time="14:00", match_count=3))
    assert not eng.should_trigger(matches_played=2, now=datetime(2026, 1, 1, 14, 0))
    assert not eng.should_trigger(matches_played=3, now=datetime(2026, 1, 1, 13, 0))
    assert eng.should_trigger(matches_played=3, now=datetime(2026, 1, 1, 14, 0))

def test_trigger_only_fires_once():
    eng = SchedulerEngine(_cfg(condition="time", time="14:00"))
    now = datetime(2026, 1, 1, 14, 0)
    assert eng.should_trigger(matches_played=0, now=now)
    eng.mark_triggered()
    assert not eng.should_trigger(matches_played=0, now=now)

def test_reset_restores_trigger_ability():
    eng = SchedulerEngine(_cfg(condition="time", time="14:00"))
    now = datetime(2026, 1, 1, 14, 0)
    eng.mark_triggered()
    assert not eng.should_trigger(matches_played=0, now=now)
    eng.reset()
    assert eng.should_trigger(matches_played=0, now=now)

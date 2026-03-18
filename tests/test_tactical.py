import pytest
from engine.tactical import TacticalEngine, MatchContext
from engine.config import TacticalRule

def _rules(*dicts):
    return [TacticalRule(**d) for d in dicts]

def _ctx(**kwargs):
    defaults = dict(score_diff=0, prev_score_diff=0, minute=0, half=1,
                    extra_time=False, penalty_shootout=False,
                    session_match_n=1, session_streak_loss=0, session_streak_win=0)
    defaults.update(kwargs)
    return MatchContext(**defaults)

def test_no_rules_returns_none():
    eng = TacticalEngine([])
    assert eng.evaluate(_ctx()) is None

def test_score_losing_triggers():
    eng = TacticalEngine(_rules({"trigger": "score_losing", "value": 1, "formation": "B"}))
    assert eng.evaluate(_ctx(score_diff=-1)) == "B"

def test_score_losing_does_not_trigger_when_drawing():
    eng = TacticalEngine(_rules({"trigger": "score_losing", "value": 1, "formation": "B"}))
    assert eng.evaluate(_ctx(score_diff=0)) is None

def test_score_winning_triggers():
    eng = TacticalEngine(_rules({"trigger": "score_winning", "value": 1, "formation": "A"}))
    assert eng.evaluate(_ctx(score_diff=1)) == "A"
    assert eng.evaluate(_ctx(score_diff=0)) is None

def test_score_drawing_triggers():
    eng = TacticalEngine(_rules({"trigger": "score_drawing", "formation": "B"}))
    assert eng.evaluate(_ctx(score_diff=0)) == "B"
    assert eng.evaluate(_ctx(score_diff=1)) is None

def test_rule_fires_only_once_per_match():
    eng = TacticalEngine(_rules({"trigger": "score_losing", "value": 1, "formation": "B"}))
    assert eng.evaluate(_ctx(score_diff=-1)) == "B"
    assert eng.evaluate(_ctx(score_diff=-1)) is None

def test_match_start_returns_formation_and_resets():
    rules = _rules(
        {"trigger": "score_losing", "value": 1, "formation": "B"},
        {"trigger": "match_start", "formation": "A"},
    )
    eng = TacticalEngine(rules)
    eng.evaluate(_ctx(score_diff=-1))
    result = eng.on_match_start()
    assert result == "A"
    assert eng.evaluate(_ctx(score_diff=-1)) == "B"

def test_time_and_score_combined():
    eng = TacticalEngine(_rules({
        "trigger": "time_and_score", "minute": 70, "score": "drawing", "formation": "C"
    }))
    assert eng.evaluate(_ctx(minute=70, score_diff=0)) == "C"
    assert eng.evaluate(_ctx(minute=65, score_diff=0)) is None

def test_first_matching_rule_wins():
    rules = _rules(
        {"trigger": "score_losing", "value": 1, "formation": "B"},
        {"trigger": "score_losing", "value": 1, "formation": "C"},
    )
    eng = TacticalEngine(rules)
    assert eng.evaluate(_ctx(score_diff=-1)) == "B"

def test_session_streak_loss():
    eng = TacticalEngine(_rules({"trigger": "session_streak_loss", "value": 3, "formation": "A"}))
    assert eng.evaluate(_ctx(session_streak_loss=3)) == "A"
    assert eng.evaluate(_ctx(session_streak_loss=2)) is None

def test_score_equalised_triggers_on_losing_to_drawing():
    # "Equalised" = trailing team (was losing) scored to level
    eng = TacticalEngine(_rules({"trigger": "score_equalised", "formation": "B"}))
    assert eng.evaluate(_ctx(score_diff=0, prev_score_diff=-1)) == "B"  # was losing, now drawing
    # winning → drawing is NOT an equalisation from our perspective
    eng2 = TacticalEngine(_rules({"trigger": "score_equalised", "formation": "B"}))
    assert eng2.evaluate(_ctx(score_diff=0, prev_score_diff=1)) is None  # was winning, now drawing — not equalised
    # already drawing → drawing: no trigger
    eng3 = TacticalEngine(_rules({"trigger": "score_equalised", "formation": "B"}))
    assert eng3.evaluate(_ctx(score_diff=0, prev_score_diff=0)) is None

def test_extra_time_start_trigger():
    eng = TacticalEngine(_rules({"trigger": "extra_time_start", "formation": "C"}))
    assert eng.evaluate(_ctx(extra_time=True)) == "C"
    assert eng.evaluate(_ctx(extra_time=False)) is None

def test_time_reached_trigger():
    eng = TacticalEngine(_rules({"trigger": "time_reached", "minute": 60, "formation": "B"}))
    assert eng.evaluate(_ctx(minute=60)) == "B"
    assert eng.evaluate(_ctx(minute=59)) is None

def test_halftime_trigger():
    eng = TacticalEngine(_rules({"trigger": "halftime", "formation": "C"}))
    assert eng.evaluate(_ctx(half=2, minute=0)) == "C"
    assert eng.evaluate(_ctx(half=1, minute=0)) is None

def test_overtime_start_trigger():
    eng = TacticalEngine(_rules({"trigger": "overtime_start", "formation": "C"}))
    assert eng.evaluate(_ctx(minute=90)) == "C"
    assert eng.evaluate(_ctx(minute=89)) is None

def test_penalty_shootout_trigger():
    eng = TacticalEngine(_rules({"trigger": "penalty_shootout", "formation": "A"}))
    assert eng.evaluate(_ctx(penalty_shootout=True)) == "A"
    assert eng.evaluate(_ctx(penalty_shootout=False)) is None

def test_session_match_n_trigger():
    eng = TacticalEngine(_rules({"trigger": "session_match_n", "value": 5, "formation": "B"}))
    assert eng.evaluate(_ctx(session_match_n=5)) == "B"
    assert eng.evaluate(_ctx(session_match_n=4)) is None

def test_session_streak_win():
    eng = TacticalEngine(_rules({"trigger": "session_streak_win", "value": 3, "formation": "A"}))
    assert eng.evaluate(_ctx(session_streak_win=3)) == "A"
    assert eng.evaluate(_ctx(session_streak_win=2)) is None

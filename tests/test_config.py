import pytest
from engine.config import ConfigManager, BotConfig, SchedulerConfig, TacticalRule

def test_default_config_created(tmp_path):
    path = tmp_path / "config.json"
    cm = ConfigManager(str(path))
    assert path.exists()

def test_load_formation(tmp_path):
    path = tmp_path / "config.json"
    cm = ConfigManager(str(path))
    assert cm.config.formation in ("A", "B", "C")

def test_save_and_reload(tmp_path):
    path = tmp_path / "config.json"
    cm = ConfigManager(str(path))
    cm.config.formation = "B"
    cm.save()
    cm2 = ConfigManager(str(path))
    assert cm2.config.formation == "B"

def test_scheduler_defaults(tmp_path):
    path = tmp_path / "config.json"
    cm = ConfigManager(str(path))
    assert cm.config.scheduler.condition in ("time", "match_count", "both")

def test_tactical_rules_default_empty(tmp_path):
    path = tmp_path / "config.json"
    cm = ConfigManager(str(path))
    assert isinstance(cm.config.tactical_rules, list)

def test_tactical_rule_roundtrip(tmp_path):
    path = tmp_path / "config.json"
    cm = ConfigManager(str(path))
    cm.config.tactical_rules = [TacticalRule(trigger="score_losing", value=1, formation="B")]
    cm.save()
    cm2 = ConfigManager(str(path))
    assert cm2.config.tactical_rules[0].trigger == "score_losing"
    assert cm2.config.tactical_rules[0].formation == "B"

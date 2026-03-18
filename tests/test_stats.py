import pytest
from engine.stats import StatsManager

def test_default_stats_zeroed(tmp_path):
    sm = StatsManager(str(tmp_path / "stats.json"))
    assert sm.stats["total"] == 0
    assert sm.stats["wins"] == 0
    assert sm.stats["draws"] == 0
    assert sm.stats["losses"] == 0
    assert sm.stats["current_streak"] == 0
    assert sm.stats["streak_type"] == "none"
    assert sm.stats["total_playtime_minutes"] == 0

def test_record_win(tmp_path):
    sm = StatsManager(str(tmp_path / "stats.json"))
    sm.record_result("win")
    assert sm.stats["wins"] == 1
    assert sm.stats["total"] == 1
    assert sm.stats["current_streak"] == 1
    assert sm.stats["streak_type"] == "win"

def test_record_loss_breaks_win_streak(tmp_path):
    sm = StatsManager(str(tmp_path / "stats.json"))
    sm.record_result("win")
    sm.record_result("win")
    sm.record_result("loss")
    assert sm.stats["current_streak"] == 1
    assert sm.stats["streak_type"] == "loss"

def test_record_draw(tmp_path):
    sm = StatsManager(str(tmp_path / "stats.json"))
    sm.record_result("win")
    sm.record_result("draw")
    assert sm.stats["draws"] == 1
    assert sm.stats["streak_type"] == "draw"
    assert sm.stats["current_streak"] == 1

def test_persist_and_reload(tmp_path):
    path = str(tmp_path / "stats.json")
    sm = StatsManager(path)
    sm.record_result("win")
    sm2 = StatsManager(path)
    assert sm2.stats["wins"] == 1

def test_add_playtime(tmp_path):
    sm = StatsManager(str(tmp_path / "stats.json"))
    sm.add_playtime(30)
    assert sm.stats["total_playtime_minutes"] == 30

def test_add_playtime_negative_raises(tmp_path):
    sm = StatsManager(str(tmp_path / "stats.json"))
    with pytest.raises(ValueError):
        sm.add_playtime(-1)

def test_record_invalid_result_raises(tmp_path):
    sm = StatsManager(str(tmp_path / "stats.json"))
    with pytest.raises(ValueError):
        sm.record_result("Win")

def test_corrupt_file_falls_back_to_defaults(tmp_path):
    path = tmp_path / "stats.json"
    path.write_text("not valid json")
    sm = StatsManager(str(path))
    assert sm.stats["total"] == 0

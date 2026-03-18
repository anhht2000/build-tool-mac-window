import cv2
import numpy as np
import os
import pytest
from unittest.mock import patch
from engine.detector import GameStateDetector, GameState

FIXTURES = os.path.join(os.path.dirname(__file__), "fixtures")

def _load(name):
    return cv2.imread(os.path.join(FIXTURES, f"{name}.png"))

def _embed(template, h=200, w=400):
    """Embed template inside a larger screen image at top-left."""
    screen = np.zeros((h, w, 3), dtype=np.uint8)
    th, tw = template.shape[:2]
    screen[:th, :tw] = template
    return screen

@pytest.fixture
def detector():
    d = GameStateDetector.__new__(GameStateDetector)
    d.threshold = 0.8
    d.templates = {
        GameState.IDLE:       _load("tmpl_idle"),
        GameState.SEARCHING:  _load("tmpl_searching"),
        GameState.IN_MATCH:   _load("tmpl_in_match"),
        GameState.RESULT:     _load("tmpl_result"),
    }
    for state, img in d.templates.items():
        assert img is not None, f"Fixture PNG for {state} failed to load — run tests/fixtures/gen_fixtures.py first"
    return d

def test_detects_idle_state(detector):
    screen = _embed(_load("tmpl_idle"))
    with patch.object(detector, "_capture", return_value=screen):
        assert detector.detect() == GameState.IDLE

def test_detects_searching_state(detector):
    screen = _embed(_load("tmpl_searching"))
    with patch.object(detector, "_capture", return_value=screen):
        assert detector.detect() == GameState.SEARCHING

def test_detects_in_match_state(detector):
    screen = _embed(_load("tmpl_in_match"))
    with patch.object(detector, "_capture", return_value=screen):
        assert detector.detect() == GameState.IN_MATCH

def test_returns_unknown_when_no_match(detector):
    screen = np.random.RandomState(42).randint(0, 64, (200, 400, 3), dtype=np.uint8)
    with patch.object(detector, "_capture", return_value=screen):
        assert detector.detect() == GameState.UNKNOWN

def test_detects_result_state(detector):
    screen = _embed(_load("tmpl_result"))
    with patch.object(detector, "_capture", return_value=screen):
        assert detector.detect() == GameState.RESULT

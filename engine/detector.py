import logging
import os
import cv2
import numpy as np
import mss
from enum import Enum, auto

logger = logging.getLogger(__name__)

class GameState(Enum):
    UNKNOWN = auto()
    IDLE = auto()
    SEARCHING = auto()
    IN_MATCH = auto()
    RESULT = auto()
    HALFTIME = auto()
    EXTRA_TIME = auto()
    PENALTY_SHOOTOUT = auto()

_STATE_FILES = {
    "state_idle":          GameState.IDLE,
    "state_searching":     GameState.SEARCHING,
    "state_in_match":      GameState.IN_MATCH,
    "state_result":        GameState.RESULT,
    "state_halftime":      GameState.HALFTIME,
    "state_extra_time":    GameState.EXTRA_TIME,
    "state_penalty":       GameState.PENALTY_SHOOTOUT,
}

class GameStateDetector:
    def __init__(self, template_dir: str = "templates", threshold: float = 0.8):
        self.threshold = threshold
        self.templates: dict = {}
        for name, state in _STATE_FILES.items():
            path = os.path.join(template_dir, f"{name}.png")
            if os.path.exists(path):
                img = cv2.imread(path)
                if img is not None:
                    self.templates[state] = img

    def detect(self) -> GameState:
        screen = self._capture()
        best_state = GameState.UNKNOWN
        best_conf = 0.0
        # templates dict only contains non-None images (validated in __init__)
        for state, tmpl in self.templates.items():
            result = cv2.matchTemplate(screen, tmpl, cv2.TM_CCOEFF_NORMED)
            _, max_val, _, _ = cv2.minMaxLoc(result)
            if np.isnan(max_val):
                continue
            if max_val > self.threshold and max_val > best_conf:
                best_conf = max_val
                best_state = state
        return best_state

    def _capture(self) -> np.ndarray:
        with mss.mss() as sct:
            monitor = sct.monitors[1]
            img = sct.grab(monitor)
            return cv2.cvtColor(np.array(img), cv2.COLOR_BGRA2BGR)

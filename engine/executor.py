import logging
import platform
import time
from pynput.mouse import Button, Controller as MouseController
from pynput.keyboard import Key, Controller as KeyboardController

logger = logging.getLogger(__name__)

# In-game hotkeys to switch formation A/B/C
_FORMATION_KEYS = {"A": "F5", "B": "F6", "C": "F7", "default": "F5"}


class ActionExecutor:
    def __init__(self, nofocus: bool = True):
        self.nofocus = nofocus
        self._mouse = MouseController()
        self._keyboard = KeyboardController()
        self._win_hwnd = None

        if nofocus and platform.system() == "Windows":
            self._setup_win32()

    def _setup_win32(self):
        try:
            import win32gui
            import win32con
            self._win32gui = win32gui
            self._win32con = win32con
        except ImportError:
            logger.warning("pywin32 not available — nofocus mode disabled")
            self.nofocus = False

    def find_game_window(self, title: str = "FIFA Online 4") -> bool:
        if platform.system() != "Windows":
            return False
        try:
            self._win_hwnd = self._win32gui.FindWindow(None, title)
            return bool(self._win_hwnd)
        except Exception as e:
            logger.warning("find_game_window failed: %s", e)
            return False

    def click(self, x: int, y: int, button: Button = Button.left):
        if self.nofocus and self._win_hwnd:
            self._win32_click(x, y)
        else:
            self._mouse.position = (x, y)
            self._mouse.press(button)
            time.sleep(0.05)
            self._mouse.release(button)

    def _win32_click(self, x: int, y: int):
        import win32api
        lParam = win32api.MAKELONG(x, y)
        self._win32gui.PostMessage(self._win_hwnd, self._win32con.WM_LBUTTONDOWN, self._win32con.MK_LBUTTON, lParam)
        time.sleep(0.05)
        self._win32gui.PostMessage(self._win_hwnd, self._win32con.WM_LBUTTONUP, 0, lParam)

    def press_key(self, key: str):
        k = getattr(Key, key.lower(), key)
        self._keyboard.press(k)
        time.sleep(0.05)
        self._keyboard.release(k)

    def change_formation(self, formation: str):
        key = _FORMATION_KEYS.get(formation)
        if key is None:
            logger.warning("Unknown formation %r — defaulting to F5", formation)
            key = _FORMATION_KEYS["default"]
        else:
            logger.info("Changing formation to %s via key %s", formation, key)
        self.press_key(key)

    def type_text(self, text: str):
        self._keyboard.type(text)

import pytest
from unittest.mock import patch, MagicMock, PropertyMock
from engine.executor import ActionExecutor
from pynput.mouse import Button
from pynput.keyboard import Key

@pytest.fixture
def executor():
    return ActionExecutor(nofocus=False)

def test_click_calls_pynput_press_release(executor):
    with patch.object(executor._mouse, "press") as mock_press, \
         patch.object(executor._mouse, "release") as mock_release, \
         patch.object(type(executor._mouse), "position", new_callable=PropertyMock) as mock_pos:
        mock_pos.return_value = (0, 0)
        executor.click(100, 200)
        mock_press.assert_called_once_with(Button.left)
        mock_release.assert_called_once_with(Button.left)

def test_press_key_calls_pynput(executor):
    with patch.object(executor._keyboard, "press") as mock_press, \
         patch.object(executor._keyboard, "release") as mock_release:
        executor.press_key("a")
        resolved = getattr(Key, "a", "a")
        mock_press.assert_called_once_with(resolved)
        mock_release.assert_called_once_with(resolved)

def test_change_formation_calls_key(executor):
    with patch.object(executor, "press_key") as mock_key:
        executor.change_formation("B")
        mock_key.assert_called_once_with("F6")

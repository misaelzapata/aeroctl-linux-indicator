import pytest
from unittest.mock import MagicMock, patch
import aeroctl_linux_indicator.tray

def test_tray_initialization():
    # We mocked out GTK and AppIndicator in conftest.py
    app = aeroctl_linux_indicator.tray.Tray()
    
    assert app.kb is not None
    assert app.indicator is not None

def test_tray_safe_block():
    app = aeroctl_linux_indicator.tray.Tray()
    mock_dev = MagicMock()
    app.kb = MagicMock()
    app.kb.__enter__.return_value = mock_dev
    
    # test passing fn
    def _fn(dev):
        dev.test_call()
    
    app._safe(_fn)
    mock_dev.test_call.assert_called_once()

@patch("aeroctl_linux_indicator.tray.AeroKeyboardRGB")
def test_tray_menu_interactions(mock_kb):
    app = aeroctl_linux_indicator.tray.Tray()
    mock_dev = mock_kb.return_value
    mock_dev.__enter__.return_value = mock_dev
    mock_dev.get_effect.return_value = {"effect": 3, "color": 1, "brightness": 100, "speed": 1, "direction": 0}
    
    app._set_brightness(50)
    app._set_effect_only("wave")
    app._set_color_only("red")
    app._toggle()
    
    mock_dev.set_effect.assert_called()

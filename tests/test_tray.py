import pytest
from unittest.mock import MagicMock, patch
import aeroctl_linux_indicator.tray

def test_tray_initialization():
    # Because we mocked out GTK and AppIndicator in conftest.py,
    # we can now safely initialize TrayApp locally.
    app = aeroctl_linux_indicator.tray.AeroCtlTray()
    
    assert app.effect_group is not None
    assert app.color_group is not None


import sys
import unittest.mock
from pathlib import Path

# Create dummy modules for gi and AyatanaAppIndicator3
sys.modules["gi"] = unittest.mock.MagicMock()
sys.modules["gi.repository"] = unittest.mock.MagicMock()
sys.modules["gi.repository.Gtk"] = unittest.mock.MagicMock()
sys.modules["gi.repository.GLib"] = unittest.mock.MagicMock()
sys.modules["gi.repository.AppIndicator3"] = unittest.mock.MagicMock()
sys.modules["gi.repository.AyatanaAppIndicator3"] = unittest.mock.MagicMock()

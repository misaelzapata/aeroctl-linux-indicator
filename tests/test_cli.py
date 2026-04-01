import sys
import argparse
from unittest.mock import patch, MagicMock
from aeroctl_linux_indicator.cli import build_parser, main

def test_parser():
    parser = build_parser()
    args = parser.parse_args(["--vid", "0x0414", "status"])
    assert args.vid == 0x0414
    assert args.cmd == "status"

@patch("aeroctl_linux_indicator.cli.AeroKeyboardRGB")
def test_cli_status(mock_kb_class):
    mock_kb_instance = mock_kb_class.return_value
    mock_kb_instance.__enter__.return_value = mock_kb_instance
    mock_kb_instance.get_effect.return_value = {"effect": "wave", "color": "red"}
    
    with patch.object(sys, "argv", ["aeroctl-kbd", "status"]):
        code = main()
        assert code == 0
        mock_kb_instance.get_effect.assert_called_once()

@patch("aeroctl_linux_indicator.cli.AeroKeyboardRGB")
def test_cli_all_commands(mock_kb_class):
    mock_kb_instance = mock_kb_class.return_value
    mock_kb_instance.__enter__.return_value = mock_kb_instance
    mock_kb_instance.get_effect.return_value = {"effect": 3, "color": 1, "brightness": 100, "speed": 1, "direction": 0}
    mock_kb_instance.get_firmware_version.return_value = "1.0"
    mock_kb_instance.raw_get.return_value = [0x80, 0, 0, 0, 0, 0, 0, 0, 0]
    from aeroctl_linux_indicator.device import DeviceSummary
    mock_kb_class.list_devices.return_value = [
        DeviceSummary(path="/dev/hidraw0", vendor_id=0x0414, product_id=0x8104, usage_page=0xFF01, usage=1, interface_number=-1, product_string="Test", manufacturer_string="Test")
    ]
    
    # test devices
    with patch.object(sys, "argv", ["aeroctl-kbd", "devices"]):
        assert main() == 0

    # test firmware
    with patch.object(sys, "argv", ["aeroctl-kbd", "firmware"]):
        assert main() == 0

    # test set
    with patch.object(sys, "argv", ["aeroctl-kbd", "set", "wave", "red"]):
        assert main() == 0

    # test off
    with patch.object(sys, "argv", ["aeroctl-kbd", "off"]):
        assert main() == 0

    # test on
    with patch.object(sys, "argv", ["aeroctl-kbd", "on"]):
        assert main() == 0

    # test toggle
    with patch.object(sys, "argv", ["aeroctl-kbd", "toggle"]):
        assert main() == 0
        
    # test reset
    with patch.object(sys, "argv", ["aeroctl-kbd", "reset"]):
        assert main() == 0

    # test raw get
    with patch.object(sys, "argv", ["aeroctl-kbd", "raw", "get", "0x80"]):
        assert main() == 0

@patch("aeroctl_linux_indicator.cli.AeroKeyboardRGB")
def test_cli_missing_branches(mock_kb):
    mock_dev = mock_kb.return_value
    mock_dev.__enter__.return_value = mock_dev
    
    # keyboard-mode set
    with patch.object(sys, "argv", ["aeroctl-kbd", "keyboard-mode", "set", "1"]):
        assert main() == 0

    # keyboard-mode get
    mock_dev.get_keyboard_mode.return_value = {"mode": 1}
    with patch.object(sys, "argv", ["aeroctl-kbd", "keyboard-mode", "get"]):
        assert main() == 0

    # raw set
    with patch.object(sys, "argv", ["aeroctl-kbd", "raw", "set", "0x80", "1", "2"]):
        assert main() == 0
        
    # off logic when brightness is 0 to avoid save state path
    mock_dev.get_effect.return_value = {"effect": 3, "color": 1, "brightness": 0, "speed": 1, "direction": 0}
    with patch.object(sys, "argv", ["aeroctl-kbd", "off"]):
        assert main() == 0
        
    # on logic without state
    with patch("aeroctl_linux_indicator.cli._load_state", return_value=None):
        with patch.object(sys, "argv", ["aeroctl-kbd", "on"]):
            assert main() == 0

@patch("aeroctl_linux_indicator.cli.AeroKeyboardRGB")
def test_cli_missing_branches(mock_kb):
    mock_dev = mock_kb.return_value
    mock_dev.__enter__.return_value = mock_dev
    
    # keyboard-mode set
    with patch.object(sys, "argv", ["aeroctl-kbd", "keyboard-mode", "set", "1"]):
        assert main() == 0

    # keyboard-mode get
    mock_dev.get_keyboard_mode.return_value = {"mode": 1}
    with patch.object(sys, "argv", ["aeroctl-kbd", "keyboard-mode", "get"]):
        assert main() == 0

    # raw set
    with patch.object(sys, "argv", ["aeroctl-kbd", "raw", "set", "0x80", "1", "2"]):
        assert main() == 0
        
    # off logic when brightness is 0 to avoid save state path
    mock_dev.get_effect.return_value = {"effect": 3, "color": 1, "brightness": 0, "speed": 1, "direction": 0}
    with patch.object(sys, "argv", ["aeroctl-kbd", "off"]):
        assert main() == 0
        
    # on logic without state
    with patch("aeroctl_linux_indicator.cli._load_state", return_value=None):
        with patch.object(sys, "argv", ["aeroctl-kbd", "on"]):
            assert main() == 0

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

import sys
from unittest.mock import MagicMock, patch

def test_imports():
    # If the mocked modules are correct, importing should not raise an ImportError
    import aeroctl_linux_indicator.cli
    import aeroctl_linux_indicator.tray
    assert aeroctl_linux_indicator.cli.EFFECTS
    assert aeroctl_linux_indicator.tray.AeroKeyboardRGB

@patch("aeroctl_linux_indicator.device.os")
@patch("aeroctl_linux_indicator.device.fcntl")
@patch("aeroctl_linux_indicator.device.glob")
def test_device_basic(mock_glob, mock_fcntl, mock_os):
    from aeroctl_linux_indicator.device import AeroKeyboardRGB
    
    mock_glob.glob.return_value = ["/sys/bus/hid/devices/0003:0414:8104.0001"]
    
    # Mocking read of report descriptor
    mock_open_func = MagicMock()
    mock_open_func.read.return_value = b'\x06\x01\xff'
    
    with patch("builtins.open", return_value=MagicMock(__enter__=MagicMock(return_value=mock_open_func))):
        with patch("aeroctl_linux_indicator.device.os.listdir", return_value=["hidraw0"]):
            with patch("aeroctl_linux_indicator.device.os.path.exists", return_value=True):
                with patch("aeroctl_linux_indicator.device.os.access", return_value=True):
                    
                    kb = AeroKeyboardRGB()
                    assert kb._find_hidraw() == "/dev/hidraw0"
                    
                    kb.open()
                    assert kb.path == "/dev/hidraw0"
                    
                    # Test packet creation and checksum
                    pkt = kb._packet(0x80)
                    assert len(pkt) == 9
                    assert sum(pkt[1:8]) + pkt[8] == 0xFF
                    
                    kb.close()
                    assert kb._fd is None

@patch("aeroctl_linux_indicator.device.os")
@patch("aeroctl_linux_indicator.device.fcntl")
def test_device_functions(mock_fcntl, mock_os):
    from aeroctl_linux_indicator.device import AeroKeyboardRGB
    
    kb = AeroKeyboardRGB()
    kb._fd = 1
    
    # firmware
    mock_fcntl.ioctl.return_value = 0
    with patch.object(kb, "_get_feature", return_value=[0x80, 0, 1, 2, 0, 0, 0, 0, 0]):
        assert kb.get_firmware_version() == "1.2"
        
    with patch.object(kb, "_get_feature", return_value=[0x80, 0, 1, 15, 0, 0, 0, 0, 0]):
        assert kb.get_firmware_version() == "1.1.5"

    # effect IO
    with patch.object(kb, "_get_feature", return_value=[0, 0, 0, 5, 2, 100, 1, 0, 0]):
        eff = kb.get_effect()
        assert eff["effect_name"] == "marquee"
        assert eff["color_name"] == "red"
        
    with patch.object(kb, "_send_feature") as mock_send:
        kb.set_effect(1, 2, 100, 3, 0)
        mock_send.assert_called_once()
        
    with patch.object(kb, "_get_feature", return_value=[0, 0, 0, 0x01]):
        mode = kb.get_keyboard_mode()
        assert mode["mode"] == 1
        
    with patch.object(kb, "_send_feature") as mock_send:
        kb.reset()
        kb.set_keyboard_mode(1)
        kb.raw_set(0x80)
        
    with patch.object(kb, "_get_feature", return_value=[0, 1, 2, 3, 4, 5, 6, 7, 8]):
        assert len(kb.raw_get(0x80)) == 9

from __future__ import annotations

import array
import fcntl
import glob
import os
from dataclasses import dataclass
from typing import Iterable


VID_DEFAULT = 0x0414
PID_DEFAULT = 0x8104

CMD_GET_FIRMWARE = 0x80
CMD_SET_EFFECT = 0x08
CMD_GET_EFFECT = 0x88
CMD_SET_KEYBOARD_MODE = 0x09
CMD_GET_KEYBOARD_MODE = 0x89
CMD_SET_KEY_MATRIX = 0x0D
CMD_GET_KEY_MATRIX = 0x8D
CMD_SET_IMAGE = 0x12
CMD_GET_IMAGE = 0x92
CMD_RESET = 0x13

EFFECTS = {
    "static": 1,
    "breathing": 2,
    "wave": 3,
    "fade": 4,
    "marquee": 5,
    "ripple": 6,
    "flash": 7,
    "neon": 8,
    "rainbow": 9,
    "raindrop": 10,
    "circle": 11,
    "hedge": 12,
    "rotate": 13,
    "custom0": 51,
    "custom1": 52,
    "custom2": 53,
    "custom3": 54,
    "custom4": 55,
}

COLORS = {
    "black": 0,
    "red": 1,
    "green": 2,
    "yellow": 3,
    "blue": 4,
    "orange": 5,
    "purple": 6,
    "white": 7,
    "random": 8,
}

EFFECTS_BY_ID = {v: k for k, v in EFFECTS.items()}
COLORS_BY_ID = {v: k for k, v in COLORS.items()}

# ioctl constants for hidraw feature reports
def _ioc(direction, typ, nr, size):
    return (direction << 30) | (size << 16) | (ord(typ) << 8) | nr

HIDIOCSFEATURE = lambda n: _ioc(3, 'H', 0x06, n)
HIDIOCGFEATURE = lambda n: _ioc(3, 'H', 0x07, n)

REPORT_SIZE = 9


@dataclass
class DeviceSummary:
    path: str
    vendor_id: int
    product_id: int
    usage_page: int
    usage: int
    interface_number: int
    product_string: str | None
    manufacturer_string: str | None


class AeroKeyboardRGB:
    """Direct hidraw communication with the ITE-829X keyboard controller."""

    def __init__(
        self,
        vendor_id: int = VID_DEFAULT,
        product_id: int = PID_DEFAULT,
        usage_page: int = 0xFF01,
        usage: int = 1,
    ) -> None:
        self.vendor_id = vendor_id
        self.product_id = product_id
        self.usage_page = usage_page
        self.usage = usage
        self._fd = None
        self.path = None

    @staticmethod
    def _checksum8(data) -> int:
        return (0xFF - (sum(data) & 0xFF)) & 0xFF

    @staticmethod
    def _find_hidraw(vendor_id=VID_DEFAULT, product_id=PID_DEFAULT, usage_page_bytes=b'\x06\x01\xff'):
        """Find the hidraw node with Usage Page 0xFF01 by scanning /sys."""
        pattern = "/sys/bus/hid/devices/0003:%04X:%04X.*" % (vendor_id, product_id)
        for path in sorted(glob.glob(pattern)):
            rd_path = os.path.join(path, "report_descriptor")
            try:
                with open(rd_path, "rb") as f:
                    rd = f.read()
            except OSError:
                continue
            if usage_page_bytes in rd:
                hidraw_dir = os.path.join(path, "hidraw")
                try:
                    entries = os.listdir(hidraw_dir)
                    if entries:
                        devpath = "/dev/" + entries[0]
                        if os.path.exists(devpath):
                            return devpath
                except OSError:
                    continue
        return None

    @staticmethod
    def list_devices(vendor_id: int = VID_DEFAULT, product_id: int = PID_DEFAULT) -> list[DeviceSummary]:
        out: list[DeviceSummary] = []
        pattern = "/sys/bus/hid/devices/0003:%04X:%04X.*" % (vendor_id, product_id)
        for path in sorted(glob.glob(pattern)):
            rd_path = os.path.join(path, "report_descriptor")
            try:
                with open(rd_path, "rb") as f:
                    rd = f.read()
            except OSError:
                continue
            hidraw_dir = os.path.join(path, "hidraw")
            try:
                entries = os.listdir(hidraw_dir)
                devpath = "/dev/" + entries[0] if entries else path
            except OSError:
                devpath = path
            up = 0
            if b'\x06\x01\xff' in rd:
                up = 0xFF01
            elif b'\x06\x00\xff' in rd:
                up = 0xFF00
            out.append(DeviceSummary(
                path=devpath, vendor_id=vendor_id, product_id=product_id,
                usage_page=up, usage=0, interface_number=-1,
                product_string="USB-HID Keyboard", manufacturer_string="Gigabyte",
            ))
        return out

    def open(self) -> None:
        if self._fd is not None:
            return
        devpath = self._find_hidraw(self.vendor_id, self.product_id)
        if devpath is None:
            raise RuntimeError(
                f"Could not find the Gigabyte keyboard ({self.vendor_id:04x}:{self.product_id:04x}).\n"
                "Check with: lsusb | grep 0414"
            )
        if not os.access(devpath, os.R_OK | os.W_OK):
            raise RuntimeError(
                f"Permission denied for {devpath}.\n"
                "Set up udev:\n"
                '  echo \'SUBSYSTEMS=="usb", ATTRS{idVendor}=="0414", '
                'ATTRS{idProduct}=="8104", MODE="0660", TAG+="uaccess"\' '
                '| sudo tee /etc/udev/rules.d/70-gigabyte-kbd.rules\n'
                "  sudo udevadm control --reload-rules && sudo udevadm trigger"
            )
        self._fd = os.open(devpath, os.O_RDWR)
        self.path = devpath

    def close(self) -> None:
        if self._fd is not None:
            os.close(self._fd)
            self._fd = None

    def __enter__(self) -> "AeroKeyboardRGB":
        self.open()
        return self

    def __exit__(self, exc_type, exc, tb) -> None:
        self.close()

    def _packet(self, b1: int, b2: int = 0, b3: int = 0, b4: int = 0, b5: int = 0, b6: int = 0, b7: int = 0) -> bytes:
        body = [0x00, b1 & 0xFF, b2 & 0xFF, b3 & 0xFF, b4 & 0xFF, b5 & 0xFF, b6 & 0xFF, b7 & 0xFF]
        return bytes(body + [self._checksum8(body)])

    def _send_feature(self, full_packet: bytes) -> None:
        if self._fd is None:
            self.open()
        buf = array.array('B', full_packet)
        fcntl.ioctl(self._fd, HIDIOCSFEATURE(len(buf)), buf, True)

    def _get_feature(self, length: int = 9) -> list[int]:
        if self._fd is None:
            self.open()
        buf = array.array('B', [0x00] * length)
        fcntl.ioctl(self._fd, HIDIOCGFEATURE(length), buf, True)
        return list(buf)

    def get_firmware_version(self) -> str:
        self._send_feature(self._packet(CMD_GET_FIRMWARE))
        rsp = self._get_feature(9)
        major = rsp[2]
        minor = rsp[3]
        return f"{major}.{minor // 10}.{minor % 10}" if minor >= 10 else f"{major}.{minor}"

    def set_effect(self, effect: int, speed: int, brightness: int, color: int, direction: int) -> None:
        self._send_feature(self._packet(CMD_SET_EFFECT, 0x00, effect, speed, brightness, color, direction))

    def get_effect(self) -> dict:
        self._send_feature(self._packet(CMD_GET_EFFECT))
        rsp = self._get_feature(9)
        return {
            "raw": rsp,
            "effect": rsp[3],
            "effect_name": EFFECTS_BY_ID.get(rsp[3], "unknown"),
            "speed": rsp[4],
            "brightness": rsp[5],
            "color": rsp[6],
            "color_name": COLORS_BY_ID.get(rsp[6], "unknown"),
            "direction": rsp[7],
        }

    def set_keyboard_mode(self, mode: int) -> None:
        self._send_feature(self._packet(CMD_SET_KEYBOARD_MODE, 0x00, mode))

    def get_keyboard_mode(self) -> dict:
        self._send_feature(self._packet(CMD_GET_KEYBOARD_MODE))
        rsp = self._get_feature(9)
        return {"raw": rsp, "mode": rsp[3] if len(rsp) > 3 else None}

    def reset(self) -> None:
        self._send_feature(self._packet(CMD_RESET, 0xFF))

    def raw_set(self, b1: int, b2: int = 0, b3: int = 0, b4: int = 0, b5: int = 0, b6: int = 0, b7: int = 0) -> None:
        self._send_feature(self._packet(b1, b2, b3, b4, b5, b6, b7))

    def raw_get(self, b1: int, b2: int = 0, b3: int = 0, b4: int = 0, b5: int = 0, b6: int = 0, b7: int = 0) -> list[int]:
        self._send_feature(self._packet(b1, b2, b3, b4, b5, b6, b7))
        return self._get_feature(9)

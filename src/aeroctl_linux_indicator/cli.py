from __future__ import annotations

import argparse
import json
from pathlib import Path

from .device import AeroKeyboardRGB, COLORS, EFFECTS

STATE_FILE = Path.home() / ".cache" / "aeroctl-kbd-state.json"


def _u8(v: str) -> int:
    return int(v, 0) & 0xFF


def _save_state(state: dict) -> None:
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
    STATE_FILE.write_text(json.dumps(state), encoding="utf-8")


def _load_state() -> dict | None:
    try:
        return json.loads(STATE_FILE.read_text(encoding="utf-8"))
    except Exception:
        return None


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="aeroctl-kbd", description="Gigabyte keyboard RGB CLI")
    p.add_argument("--vid", type=lambda x: int(x, 0), default=0x0414)
    p.add_argument("--pid", type=lambda x: int(x, 0), default=0x8104)
    p.add_argument("--usage-page", type=lambda x: int(x, 0), default=0xFF01)
    p.add_argument("--usage", type=lambda x: int(x, 0), default=1)

    sub = p.add_subparsers(dest="cmd", required=True)
    sub.add_parser("devices")
    sub.add_parser("status")
    sub.add_parser("firmware")

    s = sub.add_parser("set")
    s.add_argument("effect", choices=sorted(EFFECTS.keys()))
    s.add_argument("color", choices=sorted(COLORS.keys()))
    s.add_argument("--brightness", type=int, default=100)
    s.add_argument("--speed", type=int, default=3)
    s.add_argument("--direction", type=int, default=0)

    sub.add_parser("off")
    sub.add_parser("on")
    sub.add_parser("toggle")
    sub.add_parser("reset")

    km = sub.add_parser("keyboard-mode")
    km.add_argument("action", choices=["get", "set"])
    km.add_argument("mode", nargs="?", type=lambda x: int(x, 0))

    raw = sub.add_parser("raw")
    raw.add_argument("action", choices=["get", "set"])
    raw.add_argument("b1", type=_u8)
    raw.add_argument("b2", nargs="?", type=_u8, default=0)
    raw.add_argument("b3", nargs="?", type=_u8, default=0)
    raw.add_argument("b4", nargs="?", type=_u8, default=0)
    raw.add_argument("b5", nargs="?", type=_u8, default=0)
    raw.add_argument("b6", nargs="?", type=_u8, default=0)
    raw.add_argument("b7", nargs="?", type=_u8, default=0)

    return p


def main() -> int:
    args = build_parser().parse_args()

    if args.cmd == "devices":
        devs = AeroKeyboardRGB.list_devices(args.vid, args.pid)
        print(json.dumps([d.__dict__ for d in devs], indent=2))
        return 0

    kb = AeroKeyboardRGB(args.vid, args.pid, args.usage_page, args.usage)
    with kb:
        if args.cmd == "status":
            print(json.dumps(kb.get_effect(), indent=2))
            return 0
        if args.cmd == "firmware":
            print(kb.get_firmware_version())
            return 0
        if args.cmd == "set":
            kb.set_effect(
                EFFECTS[args.effect],
                max(0, min(255, args.speed)),
                max(0, min(255, args.brightness)),
                COLORS[args.color],
                max(0, min(255, args.direction)),
            )
            print(f"ok: {args.effect}/{args.color}")
            return 0
        if args.cmd == "off":
            cur = kb.get_effect()
            if int(cur.get("brightness", 0)) > 0:
                _save_state(
                    {
                        "effect": int(cur["effect"]),
                        "speed": int(cur["speed"]),
                        "brightness": int(cur["brightness"]),
                        "color": int(cur["color"]),
                        "direction": int(cur["direction"]),
                    }
                )
            kb.set_effect(EFFECTS["static"], 3, 0, COLORS["black"], 0)
            print("ok: off")
            return 0
        if args.cmd == "on":
            st = _load_state()
            if st:
                kb.set_effect(st["effect"], st["speed"], st["brightness"], st["color"], st["direction"])
                print("ok: on (restored)")
            else:
                kb.set_effect(EFFECTS["static"], 3, 100, COLORS["white"], 0)
                print("ok: on (default white)")
            return 0
        if args.cmd == "toggle":
            cur = kb.get_effect()
            if int(cur.get("brightness", 0)) > 0:
                _save_state(
                    {
                        "effect": int(cur["effect"]),
                        "speed": int(cur["speed"]),
                        "brightness": int(cur["brightness"]),
                        "color": int(cur["color"]),
                        "direction": int(cur["direction"]),
                    }
                )
                kb.set_effect(EFFECTS["static"], 3, 0, COLORS["black"], 0)
                print("ok: toggled off")
            else:
                st = _load_state()
                if st:
                    kb.set_effect(st["effect"], st["speed"], st["brightness"], st["color"], st["direction"])
                    print("ok: toggled on (restored)")
                else:
                    kb.set_effect(EFFECTS["static"], 3, 100, COLORS["white"], 0)
                    print("ok: toggled on (default white)")
            return 0
        if args.cmd == "reset":
            kb.reset()
            print("ok: reset")
            return 0
        if args.cmd == "keyboard-mode":
            if args.action == "get":
                print(json.dumps(kb.get_keyboard_mode(), indent=2))
                return 0
            if args.mode is None:
                raise SystemExit("keyboard-mode set requires mode")
            kb.set_keyboard_mode(args.mode)
            print(f"ok: mode={args.mode}")
            return 0
        if args.cmd == "raw":
            if args.action == "set":
                kb.raw_set(args.b1, args.b2, args.b3, args.b4, args.b5, args.b6, args.b7)
                print("ok")
                return 0
            print(json.dumps({"raw": kb.raw_get(args.b1, args.b2, args.b3, args.b4, args.b5, args.b6, args.b7)}, indent=2))
            return 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

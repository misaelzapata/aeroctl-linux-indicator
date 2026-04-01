from __future__ import annotations

import importlib
import json
import sys
from pathlib import Path

import gi

gi.require_version("Gtk", "3.0")

try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    AppIndicator = importlib.import_module("gi.repository.AyatanaAppIndicator3")
except (ValueError, ImportError):
    gi.require_version("AppIndicator3", "0.1")
    AppIndicator = importlib.import_module("gi.repository.AppIndicator3")

from gi.repository import GLib, Gtk

from .device import AeroKeyboardRGB, COLORS, EFFECTS

STATE_FILE = Path.home() / ".cache" / "aeroctl-kbd-state.json"

PRESET_EFFECTS = [
    "static", "breathing", "wave", "fade", "marquee",
    "ripple", "flash", "neon", "rainbow", "raindrop",
    "circle", "hedge", "rotate",
]

PRESET_COLORS = ["red", "green", "yellow", "blue", "orange", "purple", "white", "random"]

EFFECT_LABELS = {
    "static": "Static", "breathing": "Breathing", "wave": "Wave",
    "fade": "Fade", "marquee": "Marquee", "ripple": "Ripple",
    "flash": "Flash", "neon": "Neon", "rainbow": "Rainbow",
    "raindrop": "Raindrop", "circle": "Circle", "hedge": "Hedge", "rotate": "Rotate",
}

COLOR_LABELS = {
    "red": "Red", "green": "Green", "yellow": "Yellow", "blue": "Blue",
    "orange": "Orange", "purple": "Purple", "white": "White", "random": "Random",
}


class Tray:
    def __init__(self) -> None:
        self.kb = AeroKeyboardRGB()
        self.indicator = AppIndicator.Indicator.new(
            "aeroctl-kbd-indicator",
            "input-keyboard",
            AppIndicator.IndicatorCategory.APPLICATION_STATUS,
        )
        self.indicator.set_status(AppIndicator.IndicatorStatus.ACTIVE)
        self.indicator.set_menu(self._build_menu())

    def _safe(self, fn) -> None:
        try:
            with self.kb as dev:
                fn(dev)
        except Exception as e:
            print(f"[tray] {e}", file=sys.stderr)

    def _set(self, effect: str, color: str, brightness: int = 100, speed: int = 3, direction: int = 0) -> None:
        self._safe(lambda dev: dev.set_effect(EFFECTS[effect], speed, brightness, COLORS[color], direction))

    def _set_brightness(self, brightness: int) -> None:
        def _op(dev: AeroKeyboardRGB):
            cur = dev.get_effect()
            dev.set_effect(cur["effect"], cur["speed"], brightness, cur["color"], cur["direction"])
        self._safe(_op)

    def _set_effect_only(self, effect: str) -> None:
        def _op(dev: AeroKeyboardRGB):
            cur = dev.get_effect()
            bri = cur["brightness"] if cur["brightness"] > 0 else 100
            dev.set_effect(EFFECTS[effect], cur["speed"], bri, cur["color"], cur["direction"])
        self._safe(_op)

    def _set_color_only(self, color: str) -> None:
        def _op(dev: AeroKeyboardRGB):
            cur = dev.get_effect()
            bri = cur["brightness"] if cur["brightness"] > 0 else 100
            dev.set_effect(cur["effect"], cur["speed"], bri, COLORS[color], cur["direction"])
        self._safe(_op)

    def _save_state(self, state: dict) -> None:
        STATE_FILE.parent.mkdir(parents=True, exist_ok=True)
        STATE_FILE.write_text(json.dumps(state), encoding="utf-8")

    def _load_state(self) -> dict | None:
        try:
            return json.loads(STATE_FILE.read_text(encoding="utf-8"))
        except Exception:
            return None

    def _toggle(self) -> None:
        def _op(dev: AeroKeyboardRGB):
            cur = dev.get_effect()
            if int(cur.get("brightness", 0)) > 0:
                self._save_state(
                    {
                        "effect": int(cur["effect"]),
                        "speed": int(cur["speed"]),
                        "brightness": int(cur["brightness"]),
                        "color": int(cur["color"]),
                        "direction": int(cur["direction"]),
                    }
                )
                dev.set_effect(EFFECTS["static"], 3, 0, COLORS["black"], 0)
            else:
                st = self._load_state()
                if st:
                    dev.set_effect(st["effect"], st["speed"], st["brightness"], st["color"], st["direction"])
                else:
                    dev.set_effect(EFFECTS["static"], 3, 100, COLORS["white"], 0)

        self._safe(_op)

    def _print_status(self) -> None:
        def _op(dev: AeroKeyboardRGB):
            eff = dev.get_effect()
            eff_label = EFFECT_LABELS.get(eff["effect_name"], eff["effect_name"])
            col_label = COLOR_LABELS.get(eff["color_name"], eff["color_name"])
            print(f"{eff_label} | {col_label} | Brightness: {eff['brightness']} | Speed: {eff['speed']}")
        self._safe(_op)

    def _item(self, label: str, cb):
        item = Gtk.MenuItem(label=label)
        item.connect("activate", cb)
        return item

    def _build_menu(self):
        menu = Gtk.Menu()

        # Brightness submenu
        bright_menu = Gtk.Menu()
        for label, val in [("100%", 100), ("75%", 75), ("50%", 50), ("25%", 25), ("Off", 0)]:
            mi = self._item(label, lambda _w, v=val: self._set_brightness(v))
            bright_menu.append(mi)
        bright_root = Gtk.MenuItem(label="Brightness")
        bright_root.set_submenu(bright_menu)
        menu.append(bright_root)

        # Colors submenu
        color_menu = Gtk.Menu()
        for c in PRESET_COLORS:
            label = COLOR_LABELS.get(c, c.capitalize())
            mi = self._item(label, lambda _w, cc=c: self._set_color_only(cc))
            color_menu.append(mi)
        color_root = Gtk.MenuItem(label="Color")
        color_root.set_submenu(color_menu)
        menu.append(color_root)

        # Effects submenu
        effect_menu = Gtk.Menu()
        for e in PRESET_EFFECTS:
            label = EFFECT_LABELS.get(e, e.capitalize())
            mi = self._item(label, lambda _w, ee=e: self._set_effect_only(ee))
            effect_menu.append(mi)
        effect_root = Gtk.MenuItem(label="Effect")
        effect_root.set_submenu(effect_menu)
        menu.append(effect_root)

        menu.append(Gtk.SeparatorMenuItem())
        menu.append(self._item("Toggle On/Off", lambda _w: self._toggle()))
        menu.append(self._item("Reset", lambda _w: self._safe(lambda dev: dev.reset())))
        menu.append(self._item("Status", lambda _w: self._print_status()))

        menu.append(Gtk.SeparatorMenuItem())
        quit_item = self._item("Quit", lambda _w: Gtk.main_quit())
        menu.append(quit_item)

        menu.show_all()
        return menu


def main() -> int:
    Tray()
    GLib.idle_add(lambda: True)
    Gtk.main()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

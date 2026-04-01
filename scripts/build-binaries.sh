#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT_DIR"

PYTHON_BIN="${PYTHON_BIN:-python3}"
ARCH="${ARCH:-$(uname -m)}"
DIST_ROOT="${DIST_ROOT:-dist}"
BIN_ROOT="${DIST_ROOT}/binaries"
WORK_ROOT="${WORK_ROOT:-build/pyinstaller}"
SPEC_ROOT="${SPEC_ROOT:-build/spec}"
export PYINSTALLER_CONFIG_DIR="${PYINSTALLER_CONFIG_DIR:-$ROOT_DIR/build/pyinstaller-config}"
APPINDICATOR_IMPORT="${APPINDICATOR_IMPORT:-$("$PYTHON_BIN" - <<'PY'
import gi

try:
    gi.require_version("AyatanaAppIndicator3", "0.1")
    print("gi.repository.AyatanaAppIndicator3")
except ValueError:
    gi.require_version("AppIndicator3", "0.1")
    print("gi.repository.AppIndicator3")
PY
)}"

mkdir -p "$BIN_ROOT" "$WORK_ROOT" "$SPEC_ROOT"

"$PYTHON_BIN" -m PyInstaller \
  --noconfirm \
  --clean \
  --strip \
  --onefile \
  --name aeroctl-kbd \
  --paths src \
  --distpath "$BIN_ROOT/cli" \
  --workpath "$WORK_ROOT/cli" \
  --specpath "$SPEC_ROOT" \
  scripts/pyinstaller/aeroctl_kbd_entry.py

cp "$BIN_ROOT/cli/aeroctl-kbd" "$DIST_ROOT/aeroctl-kbd-linux-${ARCH}"

"$PYTHON_BIN" -m PyInstaller \
  --noconfirm \
  --clean \
  --strip \
  --onedir \
  --name aeroctl-kbd-tray \
  --paths src \
  --distpath "$BIN_ROOT/tray" \
  --workpath "$WORK_ROOT/tray" \
  --specpath "$SPEC_ROOT" \
  --hidden-import gi.repository.GLib \
  --hidden-import gi.repository.GObject \
  --hidden-import gi.repository.Gio \
  --hidden-import gi.repository.Gtk \
  --hidden-import "$APPINDICATOR_IMPORT" \
  scripts/pyinstaller/aeroctl_kbd_tray_entry.py

tar -C "$BIN_ROOT/tray" -czf "$DIST_ROOT/aeroctl-kbd-tray-linux-${ARCH}.tar.gz" aeroctl-kbd-tray

echo "Built artifacts:"
echo "  ${DIST_ROOT}/aeroctl-kbd-linux-${ARCH}"
echo "  ${DIST_ROOT}/aeroctl-kbd-tray-linux-${ARCH}.tar.gz"

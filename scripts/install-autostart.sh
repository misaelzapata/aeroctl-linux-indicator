#!/usr/bin/env bash
set -euo pipefail
ROOT_DIR="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$HOME/.config/autostart"
cat > "$HOME/.config/autostart/aeroctl-kbd-indicator.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=AeroCtl Keyboard Indicator
Comment=Gigabyte keyboard RGB tray daemon
Exec=${ROOT_DIR}/scripts/run-tray.sh
Icon=input-keyboard
Terminal=false
X-GNOME-Autostart-enabled=true
DESKTOP

echo "Installed: $HOME/.config/autostart/aeroctl-kbd-indicator.desktop"

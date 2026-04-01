#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

INSTALL_DIR="$HOME/.local/bin"
AUTOSTART_DIR="$HOME/.config/autostart"

echo "=== 1. Checking system dependencies ==="
bash "$ROOT_DIR/scripts/install-system-deps.sh"

echo "=== 2. Configuring USB permissions (udev rules) ==="
UDEV_RULE_FILE="/etc/udev/rules.d/70-gigabyte-kbd.rules"
if [ ! -f "$UDEV_RULE_FILE" ]; then
    echo 'SUBSYSTEMS=="usb", ATTRS{idVendor}=="0414", ATTRS{idProduct}=="8104", MODE="0660", TAG+="uaccess"' | sudo tee "$UDEV_RULE_FILE" > /dev/null
    sudo udevadm control --reload-rules && sudo udevadm trigger
    echo "udev rules created and applied."
else
    echo "udev rules already exist."
fi

echo "=== 3. Building binaries with PyInstaller ==="
# Set up a temporary enclosed virtual environment to avoid PIP PEP-668 global errors
sudo apt-get install -y python3-venv > /dev/null 2>&1 || true
python3 -m venv --system-site-packages .venv-build
.venv-build/bin/python -m pip install --upgrade pip > /dev/null 2>&1
.venv-build/bin/python -m pip install build pyinstaller > /dev/null 2>&1

# Build using the enclosed environment python
PYTHON_BIN="$ROOT_DIR/.venv-build/bin/python" bash "$ROOT_DIR/scripts/build-binaries.sh"

echo "=== 4. Installing binaries to $INSTALL_DIR ==="
mkdir -p "$INSTALL_DIR"
ARCH="$(uname -m)"

# Copy CLI
cp "$ROOT_DIR/dist/aeroctl-kbd-linux-${ARCH}" "$INSTALL_DIR/aeroctl-kbd"
chmod +x "$INSTALL_DIR/aeroctl-kbd"

# Extract and install the Tray
tar -xzf "$ROOT_DIR/dist/aeroctl-kbd-tray-linux-${ARCH}.tar.gz" -C "$ROOT_DIR/dist/"
rm -rf "$INSTALL_DIR/aeroctl-kbd-tray"
mv "$ROOT_DIR/dist/aeroctl-kbd-tray" "$INSTALL_DIR/aeroctl-kbd-tray"

echo "=== 5. Configuring Autostart ==="
mkdir -p "$AUTOSTART_DIR"
cat > "$AUTOSTART_DIR/aeroctl-kbd-indicator.desktop" <<DESKTOP
[Desktop Entry]
Type=Application
Name=AeroCtl Keyboard Indicator
Comment=Gigabyte keyboard RGB tray daemon
Exec=$INSTALL_DIR/aeroctl-kbd-tray/aeroctl-kbd-tray
Icon=input-keyboard
Terminal=false
X-GNOME-Autostart-enabled=true
DESKTOP

echo "========================================================"
echo "Installation Completed Successfully!"
echo ""
echo "The commands are available at: $INSTALL_DIR"
echo "- CLI: aeroctl-kbd"
echo "- Tray: $INSTALL_DIR/aeroctl-kbd-tray/aeroctl-kbd-tray"
echo ""
echo "Please make sure $INSTALL_DIR is in your PATH."
echo "The indicator will start automatically upon your next login."
echo "Starting the indicator for the current session..."
echo "========================================================"

# Launch the tray app in the background, detaching it from the terminal
nohup "$INSTALL_DIR/aeroctl-kbd-tray/aeroctl-kbd-tray" >/dev/null 2>&1 &

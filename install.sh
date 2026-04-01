#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$ROOT_DIR"

INSTALL_DIR="$HOME/.local/bin"
AUTOSTART_DIR="$HOME/.config/autostart"

echo "=== 1. Instalando dependencias del sistema ==="
bash "$ROOT_DIR/scripts/install-system-deps.sh"

echo "=== 2. Configurando permisos USB (udev rules) ==="
UDEV_RULE_FILE="/etc/udev/rules.d/70-gigabyte-kbd.rules"
if [ ! -f "$UDEV_RULE_FILE" ]; then
    echo 'SUBSYSTEMS=="usb", ATTRS{idVendor}=="0414", ATTRS{idProduct}=="8104", MODE="0660", TAG+="uaccess"' | sudo tee "$UDEV_RULE_FILE" > /dev/null
    sudo udevadm control --reload-rules && sudo udevadm trigger
    echo "Reglas udev creadas y aplicadas."
else
    echo "Las reglas udev ya existen."
fi

echo "=== 3. Construyendo binarios con PyInstaller ==="
# Asegurarnos de tener los requerimientos de build de python
pip install --upgrade build pyinstaller > /dev/null 2>&1 || true
bash "$ROOT_DIR/scripts/build-binaries.sh"

echo "=== 4. Instalando binarios en $INSTALL_DIR ==="
mkdir -p "$INSTALL_DIR"
ARCH="$(uname -m)"

# Copiar CLI
cp "$ROOT_DIR/dist/aeroctl-kbd-linux-${ARCH}" "$INSTALL_DIR/aeroctl-kbd"
chmod +x "$INSTALL_DIR/aeroctl-kbd"

# Extraer e Instalar el Tray
tar -xzf "$ROOT_DIR/dist/aeroctl-kbd-tray-linux-${ARCH}.tar.gz" -C "$ROOT_DIR/dist/"
rm -rf "$INSTALL_DIR/aeroctl-kbd-tray"
mv "$ROOT_DIR/dist/aeroctl-kbd-tray" "$INSTALL_DIR/aeroctl-kbd-tray"

echo "=== 5. Configurando Autostart ==="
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
echo "¡Instalación Completada con Éxito!"
echo ""
echo "Los comandos están disponibles en: $INSTALL_DIR"
echo "- CLI: aeroctl-kbd"
echo "- Tray: $INSTALL_DIR/aeroctl-kbd-tray/aeroctl-kbd-tray"
echo ""
echo "Asegúrate de que $INSTALL_DIR esté en tu variable PATH."
echo "La aplicación se iniciará automáticamente en el próximo inicio de sesión."
echo "Puedes iniciar el indicador ahora mismo ejecutando:"
echo "  $INSTALL_DIR/aeroctl-kbd-tray/aeroctl-kbd-tray &"
echo "========================================================"

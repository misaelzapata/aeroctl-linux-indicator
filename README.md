# aeroctl-linux-indicator

[ 🇬🇧 English ](#english) | [ 🇪🇸 Español ](#español)

---

<a id="english"></a>
## 🇬🇧 English

Command-line and GNOME AppIndicator tools for controlling the RGB keyboard on Gigabyte Aero laptops running Linux.

**Inspiration:** This project is heavily inspired by the Windows-only [`wtwrp/aeroctl`](https://gitlab.com/wtwrp/aeroctl) project. It aims to provide a native, lightweight, and reliable alternative specifically focused on keyboard RGB control for Linux users.

### Tested Models
* **GIGABYTE AERO X16 2WH** (Aero 16)
* **GIGABYTE AERO X16 EG61H** (Aero 16)
* *(Feel free to open a pull request to add your model if it works on your machine!)*

**Hardware Limitations Note:** Newer Gigabyte Aero models (like 12th-gen Aero 16) dropped native hardware support for advanced RGB effects (such as Ripple, Neon, Rainbow, or Per-key RGB mapping) over the USB HID protocol. These effects are now rendered via proprietary Windows software (Gigabyte Control Center). This tool only exposes the effects that your keyboard hardware natively accepts (`Static`, `Breathing`, `Wave`, `Fade`, `Marquee`, `Flash`, `Raindrop`).

### Features

* **CLI Tool (`aeroctl-kbd`)**: Full terminal control for RGB profiles, brightness, speed, directions, firmware queries, and power toggles.
* **Tray Indicator (`aeroctl-kbd-tray`)**: A lightweight GTK/Ayatana AppIndicator to change effects and colors directly from your desktop panel.
* **Automated Setup**: An installation script that automatically configures native dependencies, `udev` rules, compiles portable binaries, and registers the application for autostart.
* **Standalone**: After installation, you can move or delete the downloaded repository folder; the executed files live in `~/.local/bin/`.

### Installation and Setup (Automated)

The easiest way to install and set up the tools is using the provided automated script.

```bash
cd aeroctl-linux-indicator
./install.sh
```

**What it does:**
1. Installs GTK3 and AppIndicator system dependencies.
2. Sets up `udev` rules so you can control the keyboard without `sudo`.
3. Builds the binaries using PyInstaller.
4. Installs the binaries to `~/.local/bin/` (Make sure this directory is in your `PATH`).
5. Configures the tray app to start automatically on boot.

### Using the Binary (CLI)

Once installed, you can use the `aeroctl-kbd` binary from anywhere in your terminal:

```bash
# List matching devices
aeroctl-kbd devices

# Show current RGB state
aeroctl-kbd status

# Show firmware version
aeroctl-kbd firmware

# Set effects (requires effect and color)
aeroctl-kbd set static red --brightness 100 --speed 3 --direction 0
aeroctl-kbd set breathing blue --brightness 80
aeroctl-kbd set wave orange

# Power controls
aeroctl-kbd off
aeroctl-kbd on
aeroctl-kbd toggle

# Reset the controller
aeroctl-kbd reset
```

### Manual Setup / Development

If you prefer to run it manually or for hacking on the code:

1. **System Dependencies:** `./scripts/install-system-deps.sh`
2. **Device Permissions (udev):**
   ```bash
   echo 'SUBSYSTEMS=="usb", ATTRS{idVendor}=="0414", ATTRS{idProduct}=="8104", MODE="0660", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/70-gigabyte-kbd.rules
   sudo udevadm control --reload-rules && sudo udevadm trigger
   ```
3. **Virtual Environment:**
   ```bash
   python3 -m venv --system-site-packages venv
   source venv/bin/activate
   pip install -e .
   ```

---

<a id="español"></a>
## 🇪🇸 Español

Herramientas de línea de comandos e indicador de GNOME (AppIndicator) para controlar el teclado RGB de las laptops Gigabyte Aero en Linux.

**Inspiración:** Este proyecto está fuertemente inspirado en el proyecto original para Windows [`wtwrp/aeroctl`](https://gitlab.com/wtwrp/aeroctl). Su objetivo es proporcionar una alternativa nativa, ligera y confiable, enfocada específicamente en el control RGB del teclado para usuarios de Linux.

### Modelos Probados
* **GIGABYTE AERO X16 2WH** (Aero 16)
* **GIGABYTE AERO X16 EG61H** (Aero 16)
* *(¡Sientete libre de abrir un Pull Request para agregar tu modelo si te funciona!)*

**Nota de Limitaciones del Hardware:** Los modelos más recientes de Gigabyte Aero (como las Aero 16 de 12va generación) eliminaron el soporte nativo por hardware para efectos RGB avanzados (como Ripple, Neón, Arcoíris o mapeo RGB tecla por tecla) a través del protocolo USB HID. Estos efectos avanzados ahora son reproducidos mediante renderizado de software privativo en Windows (Gigabyte Control Center). Esta aplicación enumera los efectos que sí acepta nativamente el controlador del teclado (`Static`, `Breathing`, `Wave`, `Fade`, `Marquee`, `Flash`, `Raindrop`).

### Características

* **Herramienta CLI (`aeroctl-kbd`)**: Control total mediante la terminal para perfiles RGB, brillo, velocidad, direcciones, versión del firmware y encendido/apagado.
* **Indicador en la bandeja (`aeroctl-kbd-tray`)**: Un AppIndicator GTK/Ayatana ligero para cambiar efectos y colores directamente desde el panel de tu escritorio.
* **Configuración automatizada**: Un script de instalación que configura dependencias nativas automáticamente, reglas de `udev`, compila los binarios portables y registra el inicio automático de la aplicación.
* **Independiente**: Después de la instalación, puedes mover o borrar la carpeta del repositorio descargada; los archivos ejecutables se instalan de forma limpia en `~/.local/bin/`.

### Instalación y Configuración (Automatizada)

La forma más fácil de instalar y configurar las herramientas es utilizando el script automatizado provisto.

```bash
cd aeroctl-linux-indicator
./install.sh
```

**¿Qué hace este script?**
1. Instala las dependencias del sistema (GTK3 y AppIndicator).
2. Configura las reglas de `udev` para que puedas controlar el teclado sin necesidad de permisos `sudo`.
3. Construye los binarios ejecutables usando PyInstaller.
4. Instala los binarios en `~/.local/bin/` (Asegúrate de que este directorio esté en tu variable `PATH`).
5. Configura la aplicación de la bandeja para que se inicie automáticamente al arrancar el sistema.

### Uso del Binario (CLI)

Una vez instalado, puedes utilizar el comando `aeroctl-kbd` desde cualquier lugar en tu terminal:

```bash
# Listar periféricos compatibles
aeroctl-kbd devices

# Mostrar el estado RGB actual
aeroctl-kbd status

# Mostrar versión de firmware
aeroctl-kbd firmware

# Configurar efectos (requiere el efecto y el color)
aeroctl-kbd set static red --brightness 100 --speed 3 --direction 0
aeroctl-kbd set breathing blue --brightness 80
aeroctl-kbd set wave orange

# Controles de encendido/apagado
aeroctl-kbd off
aeroctl-kbd on
aeroctl-kbd toggle

# Reiniciar el controlador
aeroctl-kbd reset
```

### Configuración Manual / Desarrollo

Si prefieres ejecutar el código manualmente o si deseas hacer modificaciones (desarrollo):

1. **Dependencias del sistema:** `./scripts/install-system-deps.sh`
2. **Permisos de dispositivos (udev):**
   ```bash
   echo 'SUBSYSTEMS=="usb", ATTRS{idVendor}=="0414", ATTRS{idProduct}=="8104", MODE="0660", TAG+="uaccess"' | sudo tee /etc/udev/rules.d/70-gigabyte-kbd.rules
   sudo udevadm control --reload-rules && sudo udevadm trigger
   ```
3. **Entorno Virtual:**
   ```bash
   python3 -m venv --system-site-packages venv
   source venv/bin/activate
   pip install -e .
   ```

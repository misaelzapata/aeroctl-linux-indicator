#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."

# Clean snap environment that breaks GTK/GLib
unset GTK_PATH GDK_PIXBUF_MODULE_FILE GDK_PIXBUF_MODULEDIR GTK_EXE_PREFIX
unset GSETTINGS_SCHEMA_DIR GIO_MODULE_DIR SNAP_LIBRARY_PATH

export PYTHONPATH=src
exec python3 -m aeroctl_linux_indicator.tray

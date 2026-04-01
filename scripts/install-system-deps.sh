#!/usr/bin/env bash
set -euo pipefail

sudo apt-get update
if apt-cache show gir1.2-ayatanaappindicator3-0.1 >/dev/null 2>&1; then
  sudo apt-get install -y python3-gi gir1.2-gtk-3.0 gir1.2-ayatanaappindicator3-0.1
else
  sudo apt-get install -y python3-gi gir1.2-gtk-3.0 gir1.2-appindicator3-0.1
fi

echo "System dependencies installed."

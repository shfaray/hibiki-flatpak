#!/bin/sh
# Installed as /app/bin/hibiki by the Flatpak build.
# Flatpak remote: https://shfaray.github.io/hibiki-flatpak/
# Launcher for the Electron build unpacked from the upstream AppImage.
set -eu

# The AppImage ships a few libraries (libnotify, libappindicator, ...) next to the binary;
# keep the same search path its AppRun would have set.
export LD_LIBRARY_PATH="/app/hibiki/usr/lib${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
export GSETTINGS_SCHEMA_DIR="/app/hibiki/usr/share/glib-2.0/schemas${GSETTINGS_SCHEMA_DIR:+:$GSETTINGS_SCHEMA_DIR}"
export XDG_DATA_DIRS="/app/hibiki/usr/share:${XDG_DATA_DIRS:-/usr/share}"

# If hibiki was started from a terminal inside an AppImage, APPIMAGE would still be set and the
# in-app updater would try to replace that file. This copy is managed by Flatpak instead.
unset APPIMAGE

# zypak (from the Electron base app) makes Chromium's sandbox work inside the Flatpak sandbox.
exec zypak-wrapper /app/hibiki/hibiki-desktop "$@"

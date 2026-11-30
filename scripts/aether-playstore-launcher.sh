#!/bin/bash
# ==============================================================================
# AetherOS Real Google Play Store Launcher (Waydroid GAPPS + Cage on X11)
# Launches the real mobile Google Play Store UI inside a desktop window.
# ==============================================================================

set -e

if ! command -v waydroid >/dev/null 2>&1; then
    zenity --error --title="AetherOS Play Store" --text="Waydroid is not installed in this session." 2>/dev/null || true
    exit 1
fi

# Ensure binder kernel module is loaded if available
sudo modprobe binder_linux devices="binder,hwbinder,vndbinder" 2>/dev/null || true
sudo systemctl start waydroid-container 2>/dev/null || true

# Check if Android 14 GAPPS image is already initialized
if [ ! -f /var/lib/waydroid/images/system.img ]; then
    if zenity --question \
        --title="Activate Google Play Store (Android 14)" \
        --text="First-time setup: Download official Android 14 + Google Play Services (~1.2 GB) and launch the real mobile Google Play Store?" \
        --ok-label="Download & Launch Play Store" \
        --cancel-label="Open AetherOS Store Hub" 2>/dev/null; then
        gnome-terminal --title="AetherOS Android 14 + Google Play Setup" -- bash -c '
            echo "==> Initializing Android 14 with Google Play Services (GAPPS)..."
            sudo waydroid init -s GAPPS -f
            sudo systemctl restart waydroid-container
            echo "==> Launching Google Play Store..."
            if command -v cage >/dev/null 2>&1; then
                cage -- waydroid app launch com.android.vending &
            else
                waydroid show-full-ui &
            fi
            sleep 3
        '
        exit 0
    else
        exec python3 /usr/local/bin/aether-playstore.py
    fi
fi

# Already initialized -> launch real mobile Google Play Store inside nested Wayland window
if [ -n "${WAYLAND_DISPLAY:-}" ]; then
    exec waydroid app launch com.android.vending
elif command -v cage >/dev/null 2>&1; then
    exec cage -- sh -c "waydroid session start & sleep 3 && waydroid app launch com.android.vending"
else
    exec waydroid show-full-ui
fi

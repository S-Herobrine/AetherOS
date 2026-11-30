#!/usr/bin/env python3
"""
AetherOS Universal Hub (7-in-1 OS Control Center)
Forced Dark Frosted-Glass UI with Windows, Android 14 + GMS, macOS, Linux, NavaOS & FlowOS.
"""

import subprocess
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gio, GLib
from aether_ui import apply_aether_header

CSS = b"""
window {
    background-color: #100e22;
    color: #ffffff;
}
.hub-banner {
    background-image: linear-gradient(135deg, rgba(79, 134, 247, 0.32), rgba(124, 58, 237, 0.32));
    border: 1px solid rgba(255, 255, 255, 0.18);
    border-radius: 20px;
    padding: 18px;
}
.hub-card {
    background-image: linear-gradient(145deg, rgba(34, 31, 66, 0.92), rgba(22, 20, 46, 0.92));
    border: 1px solid rgba(130, 150, 255, 0.24);
    border-radius: 18px;
    padding: 16px;
}
.hub-card:hover {
    background-image: linear-gradient(145deg, rgba(54, 62, 120, 0.95), rgba(32, 34, 76, 0.95));
    border-color: rgba(100, 170, 255, 0.70);
}
.action-btn {
    background-image: linear-gradient(90deg, #4F86F7, #7C3AED);
    color: #ffffff;
    font-weight: 700;
    border-radius: 999px;
    padding: 8px 16px;
    border: none;
}
.pill-btn {
    background-color: rgba(255, 255, 255, 0.12);
    color: #ffffff;
    font-weight: 600;
    border-radius: 999px;
    padding: 8px 16px;
    border: 1px solid rgba(255, 255, 255, 0.20);
}
.card-title { color: #ffffff; }
.muted { color: #b8b4d0; }
notebook > header {
    background-color: rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 4px;
}
notebook > header > tabs > tab {
    color: #c2bedb;
    padding: 6px 14px;
    border-radius: 8px;
}
notebook > header > tabs > tab:checked {
    background-color: rgba(79, 134, 247, 0.35);
    color: #ffffff;
    font-weight: 700;
}
"""


def get_ram_summary():
    try:
        mem = {}
        with open("/proc/meminfo", "r") as f:
            for line in f:
                k, v = line.split(":", 1)
                mem[k.strip()] = int(v.strip().split()[0])
        total = mem.get("MemTotal", 1) // 1024
        avail = mem.get("MemAvailable", 1) // 1024
        used = max(0, total - avail)
        return f"{used} MB / {total} MB RAM Active (zRAM Compressed Swap)"
    except Exception:
        return "FlowOS Low-Memory Engine Active"


class UniversalHubWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AetherOS — One Ecosystem. Infinite Possibilities.")
        self.set_default_size(920, 620)
        apply_aether_header(self, "One Ecosystem. Infinite Possibilities.")

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        root.set_margin_top(16)
        root.set_margin_bottom(16)
        root.set_margin_start(18)
        root.set_margin_end(18)
        self.set_child(root)

        banner = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=14)
        banner.add_css_class("hub-banner")

        btxt = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
        btxt.set_hexpand(True)
        t = Gtk.Label(xalign=0)
        t.set_markup("<span size='x-large' weight='bold' foreground='#ffffff'>AetherOS 1.0 — One Ecosystem. Infinite Possibilities.</span>")
        s = Gtk.Label(
            label="Windows 11 UX  •  Android 14 + GMS  •  NavaOS Glass  •  FlowOS Hybrid  •  macOS  •  Ubuntu Linux",
            xalign=0,
        )
        s.add_css_class("muted")
        self.ram_lbl = Gtk.Label(label=get_ram_summary(), xalign=0)
        self.ram_lbl.add_css_class("card-title")
        btxt.append(t)
        btxt.append(s)
        btxt.append(self.ram_lbl)
        banner.append(btxt)

        cc_btn = Gtk.Button(label="🎛️ Control Center")
        cc_btn.add_css_class("pill-btn")
        cc_btn.connect("clicked", lambda _b: subprocess.Popen(["python3", "/usr/local/bin/aether-control-center.py"]))
        banner.append(cc_btn)

        install_btn = Gtk.Button(label="🚀 Install OS")
        install_btn.add_css_class("action-btn")
        install_btn.connect("clicked", lambda _b: subprocess.Popen(["sudo", "-E", "calamares"]))
        banner.append(install_btn)
        root.append(banner)

        notebook = Gtk.Notebook()
        notebook.set_vexpand(True)
        root.append(notebook)

        tab1 = self._build_grid([
            ("preferences-desktop", "Windows 11 Layer", "Wine + DXVK runtime for .exe apps, games & Explorer tabs.", "Run .EXE App", ["bash", "/usr/local/bin/aether-windows-runner.sh"]),
            ("system-software-install", "Android 14 + GMS", "Google Play Store, Play Services, MicroG & .apk sideloader.", "Open Play Store", ["python3", "/usr/local/bin/aether-playstore.py"]),
            ("applications-system", "macOS Runtime", "Darling Mach-O layer for .dmg & .app compatibility tools.", "Run .DMG App", ["bash", "/usr/local/bin/aether-macos-runner.sh"]),
            ("system-file-manager", "AetherOS Files", "Ubuntu 24.04 LTS + Explorer-style File Manager.", "Open Files", ["python3", "/usr/local/bin/satasos-files.py"]),
            ("utilities-system-monitor", "System Monitor", "Live CPU, RAM, Disk, Network & Diagnostics bento dashboard.", "Open Monitor", ["python3", "/usr/local/bin/aether-monitor.py"]),
            ("preferences-system", "Personalization & Tweaks", "Customize glass theme, dock, fonts & FlowOS performance.", "Open Settings", ["python3", "/usr/local/bin/satasos-settings.py"]),
        ])
        notebook.append_page(tab1, Gtk.Label(label="🌐 7-in-1 Ecosystems"))

        tab2 = self._build_grid([
            ("system-software-install", "Google Play Store", "Browse & install Android 14 apps inside Waydroid container.", "Open Play Store", ["python3", "/usr/local/bin/aether-playstore.py"]),
            ("web-browser", "Chrome / YouTube Web", "Open browser for Gmail, Maps, Drive & @ZeroToBootOfficial.", "Open Browser", ["firefox", "https://www.youtube.com/@ZeroToBootOfficial"]),
            ("package-x-generic", "Direct APK Installer", "Sideload any Android .apk package directly from disk.", "Sideload .APK", ["sh", "-c", "FILE=$(zenity --file-selection --file-filter='*.apk' 2>/dev/null) && waydroid app install \"$FILE\""]),
            ("security-high", "GMS & MicroG Bridge", "Initialize Android 14 container with Google Play Services.", "Init Waydroid GMS", ["gnome-terminal", "--", "bash", "-c", "echo 'Run: sudo waydroid init -s GAPPS'; read"]),
        ])
        notebook.append_page(tab2, Gtk.Label(label="📱 Android & GMS"))

        tab3 = self._build_grid([
            ("applications-games", "Wine / Proton Gaming", "DirectX to Vulkan (DXVK) gaming & .exe runner.", "Launch Game / .EXE", ["bash", "/usr/local/bin/aether-windows-runner.sh"]),
            ("utilities-terminal", "PowerShell & Bash", "Modern developer terminal with Git, Python 3 & APT.", "Open Terminal", ["gnome-terminal"]),
            ("preferences-desktop-notification", "Notification Center", "Messages, Gmail, Calendar & System Alerts panel.", "Open Notifications", ["python3", "/usr/local/bin/aether-notifications.py"]),
            ("preferences-desktop-wallpaper", "NavaOS Widgets", "Floating CPU, RAM, Clock & Note desktop gadgets.", "Launch Widgets", ["python3", "/usr/local/bin/apexos-widgets.py"]),
        ])
        notebook.append_page(tab3, Gtk.Label(label="🎮 Gaming & Dev"))

        GLib.timeout_add_seconds(3, self.refresh_ram)

    def _build_grid(self, items):
        grid = Gtk.Grid(row_spacing=12, column_spacing=12, column_homogeneous=True)
        grid.set_margin_top(12)
        grid.set_margin_bottom(8)
        for idx, (icon_name, ctitle, cdesc, cbtn, cmd) in enumerate(items):
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            box.add_css_class("hub-card")
            hdr = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            ico = Gtk.Image.new_from_icon_name(icon_name)
            ico.set_pixel_size(32)
            lbl_t = Gtk.Label(xalign=0)
            lbl_t.set_markup(f"<span size='large' weight='bold' foreground='#ffffff'>{ctitle}</span>")
            hdr.append(ico)
            hdr.append(lbl_t)

            lbl_d = Gtk.Label(label=cdesc, xalign=0, wrap=True)
            lbl_d.add_css_class("muted")
            lbl_d.set_vexpand(True)

            btn = Gtk.Button(label=cbtn)
            btn.add_css_class("action-btn")
            btn.connect("clicked", lambda _b, command=cmd: subprocess.Popen(command))

            box.append(hdr)
            box.append(lbl_d)
            box.append(btn)
            grid.attach(box, idx % 3, idx // 3, 1, 1)
        return grid

    def refresh_ram(self):
        self.ram_lbl.set_text(get_ram_summary())
        return True


class UniversalHubApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.aetheros.hub", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        win = self.props.active_window or UniversalHubWindow(self)
        win.present()


if __name__ == "__main__":
    app = UniversalHubApp()
    app.run(None)

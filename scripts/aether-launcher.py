#!/usr/bin/env python3
"""
AetherOS App Launcher (4-Platform Unified Edition)
Clean dark launcher for Windows, Android 14 (Play Store), macOS, and Linux Native apps.
"""

import subprocess
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gio
from aether_ui import apply_aether_header

CSS = b"""
window {
    background-color: #161622;
    color: #ffffff;
}
.search-pill {
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 999px;
    color: #ffffff;
    padding: 4px 12px;
}
.app-tile {
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 16px;
    padding: 12px 8px;
    color: #ffffff;
}
.app-tile:hover {
    background-color: rgba(79, 134, 247, 0.25);
    border-color: rgba(79, 134, 247, 0.70);
}
"""

APPS = [
    ("Universal Hub", "preferences-desktop", ["python3", "/usr/local/bin/aether-hub.py"]),
    ("Play Store", "system-software-install", ["python3", "/usr/local/bin/aether-playstore.py"]),
    ("Files", "system-file-manager", ["python3", "/usr/local/bin/satasos-files.py"]),
    ("Browser", "web-browser", ["firefox"]),
    ("Terminal", "utilities-terminal", ["gnome-terminal"]),
    ("Settings", "preferences-system", ["python3", "/usr/local/bin/satasos-settings.py"]),
    ("Windows (.exe)", "applications-games", ["bash", "/usr/local/bin/aether-windows-runner.sh"]),
    ("macOS (.dmg)", "applications-other", ["bash", "/usr/local/bin/aether-macos-runner.sh"]),
    ("System Monitor", "utilities-system-monitor", ["python3", "/usr/local/bin/aether-monitor.py"]),
    ("Control Center", "preferences-desktop-display", ["python3", "/usr/local/bin/aether-control-center.py"]),
    ("YouTube", "multimedia-video-player", ["firefox", "https://www.youtube.com/@ZeroToBootOfficial"]),
    ("Install OS", "system-os-install", ["sudo", "-E", "calamares"]),
]


class LauncherWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AetherOS App Launcher")
        self.set_default_size(680, 440)
        apply_aether_header(self, "App Launcher")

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

        self.search = Gtk.SearchEntry(placeholder_text="Search AetherOS apps...")
        self.search.add_css_class("search-pill")
        self.search.connect("search-changed", lambda _e: self.refresh_grid())
        root.append(self.search)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_vexpand(True)
        self.flow = Gtk.FlowBox()
        self.flow.set_valign(Gtk.Align.START)
        self.flow.set_max_children_per_line(4)
        self.flow.set_min_children_per_line(3)
        self.flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.flow.set_row_spacing(12)
        self.flow.set_column_spacing(12)
        scrolled.set_child(self.flow)
        root.append(scrolled)
        self.refresh_grid()

    def refresh_grid(self):
        child = self.flow.get_first_child()
        while child:
            nxt = child.get_next_sibling()
            self.flow.remove(child)
            child = nxt
        q = self.search.get_text().strip().lower()
        for name, icon_name, cmd in APPS:
            if q and q not in name.lower():
                continue
            btn = Gtk.Button()
            btn.add_css_class("app-tile")
            btn.set_size_request(135, 94)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            box.set_valign(Gtk.Align.CENTER)
            ico = Gtk.Image.new_from_icon_name(icon_name)
            ico.set_pixel_size(38)
            txt = Gtk.Label(use_markup=True, label=f"<b>{name}</b>")
            box.append(ico)
            box.append(txt)
            btn.set_child(box)
            btn.connect("clicked", lambda _b, c=cmd: (subprocess.Popen(c), self.close()))
            self.flow.append(btn)


class LauncherApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.aetheros.launcher", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        win = self.props.active_window or LauncherWindow(self)
        win.present()


if __name__ == "__main__":
    app = LauncherApp()
    app.run(None)

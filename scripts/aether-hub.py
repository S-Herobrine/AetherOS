#!/usr/bin/env python3
"""
AetherOS Universal Hub (4-Platform Unified Edition — Concept Image Matched)
Clean 2x2 grid for Windows, Android 14 (Google Play), macOS, and Linux Native.
"""

import os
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
.plat-card {
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 16px;
    padding: 20px;
}
.plat-card:hover {
    background-color: rgba(79, 134, 247, 0.16);
    border-color: rgba(79, 134, 247, 0.55);
}
.status-dot {
    color: #3DDC84;
    font-size: 12px;
    font-weight: 700;
}
.status-warn {
    color: #FBBF24;
    font-size: 12px;
    font-weight: 700;
}
.muted { color: #a4a0b8; }
"""


class UniversalHubWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AetherOS Universal Hub")
        self.set_default_size(640, 460)
        apply_aether_header(self, "Universal Hub")

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        grid = Gtk.Grid(row_spacing=16, column_spacing=16, column_homogeneous=True, row_homogeneous=True)
        grid.set_margin_top(22)
        grid.set_margin_bottom(22)
        grid.set_margin_start(22)
        grid.set_margin_end(22)
        self.set_child(grid)

        has_wine = os.system("which wine >/dev/null 2>&1") == 0
        has_waydroid = os.system("which waydroid >/dev/null 2>&1") == 0
        has_dmg = os.system("which dmg2img >/dev/null 2>&1") == 0

        platforms = [
            ("preferences-desktop", "Windows", ".exe via Wine", has_wine, ["bash", "/usr/local/bin/aether-windows-runner.sh"]),
            ("system-software-install", "Android 14", "Google Play Services (Waydroid)", has_waydroid, ["python3", "/usr/local/bin/aether-playstore.py"]),
            ("applications-other", "macOS", ".dmg via Darling", has_dmg, ["bash", "/usr/local/bin/aether-macos-runner.sh"]),
            ("utilities-terminal", "Linux Native", ".deb packages", True, ["gnome-terminal"]),
        ]

        for idx, (icon_name, title, sub, active, cmd) in enumerate(platforms):
            btn = Gtk.Button()
            btn.add_css_class("plat-card")
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            box.set_valign(Gtk.Align.CENTER)

            top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
            sp = Gtk.Box()
            sp.set_hexpand(True)
            dot = Gtk.Label(label="● Active" if active else "● Setup")
            dot.add_css_class("status-dot" if active else "status-warn")
            top.append(sp)
            top.append(dot)
            box.append(top)

            ico = Gtk.Image.new_from_icon_name(icon_name)
            ico.set_pixel_size(48)
            box.append(ico)

            lbl_t = Gtk.Label(use_markup=True, label=f"<span size='x-large' weight='bold'>{title}</span>")
            lbl_s = Gtk.Label(label=sub)
            lbl_s.add_css_class("muted")
            box.append(lbl_t)
            box.append(lbl_s)

            btn.set_child(box)
            btn.connect("clicked", lambda _b, c=cmd: subprocess.Popen(c))
            grid.attach(btn, idx % 2, idx // 2, 1, 1)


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

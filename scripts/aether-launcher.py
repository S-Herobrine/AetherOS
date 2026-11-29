#!/usr/bin/env python3
"""
AetherOS Liquid Glass App Launcher (Image 1 Blueprint)
Search bar, All/Apps/Games/System filters, 4x3 glowing app grid, and live system sidebar.
"""

import os
import shutil
import subprocess
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gio, GLib

CSS = b"""
window {
    background-color: rgba(16, 15, 34, 0.94);
    color: #ffffff;
    border: 1px solid rgba(255, 255, 255, 0.16);
    border-radius: 22px;
}
.search-pill {
    background-color: rgba(255, 255, 255, 0.08);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 999px;
    color: #ffffff;
    padding: 4px 12px;
}
.filter-btn {
    background-color: rgba(255, 255, 255, 0.06);
    color: #cfcbe2;
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
}
.filter-btn-active {
    background-color: #4F86F7;
    color: #ffffff;
    font-weight: 700;
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 12px;
}
.app-tile {
    background-color: rgba(255, 255, 255, 0.05);
    border: 1px solid rgba(124, 140, 255, 0.25);
    border-radius: 18px;
    padding: 12px 8px;
}
.app-tile:hover {
    background-color: rgba(79, 134, 247, 0.22);
    border-color: rgba(124, 180, 255, 0.75);
}
.stat-card {
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 14px;
    padding: 10px;
}
.muted { color: #a4a0b8; }
"""

APPS = [
    ("Chrome", "Apps", "🌐", ["firefox"]),
    ("YouTube", "Apps", "▶️", ["firefox", "https://www.youtube.com/@ZeroToBootOfficial"]),
    ("Play Store", "Apps", "🛍️", ["python3", "/usr/local/bin/aether-playstore.py"]),
    ("Files", "System", "📁", ["python3", "/usr/local/bin/satasos-files.py"]),
    ("Settings", "System", "⚙️", ["python3", "/usr/local/bin/satasos-settings.py"]),
    ("Control Center", "System", "🎛️", ["python3", "/usr/local/bin/aether-control-center.py"]),
    ("System Monitor", "System", "📊", ["python3", "/usr/local/bin/aether-monitor.py"]),
    ("Notifications", "System", "🔔", ["python3", "/usr/local/bin/aether-notifications.py"]),
    ("Windows (.exe)", "Games", "🪟", ["bash", "/usr/local/bin/aether-windows-runner.sh"]),
    ("macOS (.dmg)", "Apps", "🍎", ["bash", "/usr/local/bin/aether-macos-runner.sh"]),
    ("Widgets", "System", "🧩", ["python3", "/usr/local/bin/apexos-widgets.py"]),
    ("Terminal", "System", "💻", ["gnome-terminal"]),
]


def read_live_stats():
    try:
        mem = {}
        with open("/proc/meminfo") as f:
            for line in f:
                k, v = line.split(":", 1)
                mem[k.strip()] = int(v.strip().split()[0])
        total_mb = max(1, mem.get("MemTotal", 1024) // 1024)
        avail_mb = mem.get("MemAvailable", 512) // 1024
        used_mb = max(0, total_mb - avail_mb)
        ram_pct = int((used_mb / total_mb) * 100)
    except Exception:
        used_mb, total_mb, ram_pct = 380, 4096, 12

    try:
        du = shutil.disk_usage("/")
        disk_free_gb = du.free // (1024 ** 3)
        disk_pct = int((du.used / max(1, du.total)) * 100)
    except Exception:
        disk_free_gb, disk_pct = 12, 28

    try:
        load1 = os.getloadavg()[0]
        cpu_pct = min(99, max(4, int(load1 * 25)))
    except Exception:
        cpu_pct = 14

    return used_mb, total_mb, ram_pct, cpu_pct, disk_free_gb, disk_pct


class LauncherWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AetherOS — One Ecosystem. Infinite Possibilities.")
        self.set_default_size(840, 520)
        self.current_cat = "All"
        self.filter_buttons = {}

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

        # Top Bar: Brand + Search + Filters
        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        brand = Gtk.Label(xalign=0)
        brand.set_markup("<b>AetherOS</b> <span size='small' foreground='#a4a0b8'>One Ecosystem</span>")
        top.append(brand)

        self.search = Gtk.SearchEntry(placeholder_text="Search AetherOS...")
        self.search.add_css_class("search-pill")
        self.search.set_hexpand(True)
        self.search.connect("search-changed", lambda _e: self.refresh_grid())
        top.append(self.search)

        for cat in ("All", "Apps", "Games", "System"):
            b = Gtk.Button(label=cat)
            b.add_css_class("filter-btn-active" if cat == "All" else "filter-btn")
            b.connect("clicked", self.on_filter, cat)
            self.filter_buttons[cat] = b
            top.append(b)
        root.append(top)

        # Body: 4x3 App Grid + Right Mini System Stats Sidebar
        body = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=16)
        body.set_vexpand(True)

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_hexpand(True)
        self.flow = Gtk.FlowBox()
        self.flow.set_valign(Gtk.Align.START)
        self.flow.set_max_children_per_line(4)
        self.flow.set_min_children_per_line(3)
        self.flow.set_selection_mode(Gtk.SelectionMode.NONE)
        self.flow.set_row_spacing(12)
        self.flow.set_column_spacing(12)
        scrolled.set_child(self.flow)
        body.append(scrolled)

        # Right System Stats Panel (Image 1 style)
        sidebar = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        sidebar.set_size_request(210, -1)

        self.ram_card = Gtk.Label(xalign=0, wrap=True)
        self.cpu_card = Gtk.Label(xalign=0, wrap=True)
        self.disk_card = Gtk.Label(xalign=0, wrap=True)
        for lbl in (self.ram_card, self.cpu_card, self.disk_card):
            c = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            c.add_css_class("stat-card")
            c.append(lbl)
            sidebar.append(c)

        hub_btn = Gtk.Button(label="✨ 7-in-1 Universal Hub")
        hub_btn.add_css_class("filter-btn-active")
        hub_btn.connect("clicked", lambda _b: self.launch(["python3", "/usr/local/bin/aether-hub.py"]))
        sidebar.append(hub_btn)

        inst_btn = Gtk.Button(label="🚀 Install AetherOS")
        inst_btn.add_css_class("filter-btn")
        inst_btn.connect("clicked", lambda _b: self.launch(["sudo", "-E", "calamares"]))
        sidebar.append(inst_btn)

        body.append(sidebar)
        root.append(body)

        self.refresh_grid()
        self.update_stats()
        GLib.timeout_add_seconds(3, self.update_stats)

    def on_filter(self, _btn, cat):
        self.current_cat = cat
        for k, b in self.filter_buttons.items():
            b.remove_css_class("filter-btn-active")
            b.remove_css_class("filter-btn")
            b.add_css_class("filter-btn-active" if k == cat else "filter-btn")
        self.refresh_grid()

    def refresh_grid(self):
        child = self.flow.get_first_child()
        while child:
            nxt = child.get_next_sibling()
            self.flow.remove(child)
            child = nxt
        q = self.search.get_text().strip().lower()
        for name, cat, icon, cmd in APPS:
            if self.current_cat != "All" and cat != self.current_cat:
                continue
            if q and q not in name.lower():
                continue
            btn = Gtk.Button()
            btn.add_css_class("app-tile")
            btn.set_size_request(125, 96)
            box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            box.set_valign(Gtk.Align.CENTER)
            ico = Gtk.Label(use_markup=True, label=f"<span size='xx-large'>{icon}</span>")
            txt = Gtk.Label(label=name)
            box.append(ico)
            box.append(txt)
            btn.set_child(box)
            btn.connect("clicked", lambda _b, c=cmd: self.launch(c))
            self.flow.append(btn)

    def launch(self, cmd):
        subprocess.Popen(cmd)
        self.close()

    def update_stats(self):
        used_mb, total_mb, ram_pct, cpu_pct, disk_free_gb, disk_pct = read_live_stats()
        self.ram_card.set_markup(f"<span size='small' foreground='#a4a0b8'>Memory</span>\n<span size='large' weight='bold'>{used_mb} MB</span>\n<span size='x-small' foreground='#4F86F7'>{ram_pct}% of {total_mb} MB</span>")
        self.cpu_card.set_markup(f"<span size='small' foreground='#a4a0b8'>CPU Activity</span>\n<span size='large' weight='bold'>{cpu_pct}%</span>\n<span size='x-small' foreground='#3DDC84'>FlowOS Fast Kernel</span>")
        self.disk_card.set_markup(f"<span size='small' foreground='#a4a0b8'>Storage</span>\n<span size='large' weight='bold'>{disk_free_gb} GB Free</span>\n<span size='x-small' foreground='#a4a0b8'>{disk_pct}% used</span>")
        return True


class LauncherApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.aetheros.launcher", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        win = self.props.active_window or LauncherWindow(self)
        win.present()


if __name__ == "__main__":
    app = LauncherApp()
    app.run(None)

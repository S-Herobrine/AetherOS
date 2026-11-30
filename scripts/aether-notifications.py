#!/usr/bin/env python3
"""
AetherOS Notification Center (Image 8 Blueprint)
Glass cards for Messages, Gmail, Calendar, System Alerts, Clock, and Quick Actions.
"""

import time
import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw, Gio, GLib
from aether_ui import apply_aether_header

CSS = b"""
window {
    background-color: rgba(14, 12, 30, 0.95);
    color: #ffffff;
    border-radius: 20px;
}
.nc-card {
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.14);
    border-radius: 16px;
    padding: 12px;
}
.nc-btn {
    background-color: #4F86F7;
    color: #ffffff;
    font-weight: 700;
    border-radius: 10px;
    padding: 6px 12px;
}
.muted { color: #a4a0b8; }
"""


class NotificationCenterWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AetherOS Notification Center")
        self.set_default_size(420, 620)
        self.set_resizable(False)
        apply_aether_header(self, "Notification Center")

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        root.set_margin_top(16)
        root.set_margin_bottom(16)
        root.set_margin_start(16)
        root.set_margin_end(16)
        self.set_child(root)

        # Top Clock & Date Card
        top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        top.add_css_class("nc-card")
        self.clock_lbl = Gtk.Label(xalign=0)
        self.clock_lbl.set_hexpand(True)
        self.date_lbl = Gtk.Label(xalign=1)
        top.append(self.clock_lbl)
        top.append(self.date_lbl)
        root.append(top)

        # Notification Cards List
        self.list_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.list_box.set_vexpand(True)
        cards = [
            ("💬 Messages", "ZeroToBootOfficial: New AetherOS build is live!"),
            ("📧 Gmail", "GitHub Actions: AetherOS-1.0-Standard ISO ready."),
            ("📅 Calendar", "Launch Countdown: December 23, 2026"),
            ("🛡️ System Alerts", "AetherOS 1.0 Unified Engine: All systems optimal."),
        ]
        for title, body in cards:
            c = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=4)
            c.add_css_class("nc-card")
            t = Gtk.Label(xalign=0)
            t.set_markup(f"<b>{title}</b>")
            b = Gtk.Label(label=body, xalign=0, wrap=True)
            b.add_css_class("muted")
            c.append(t)
            c.append(b)
            self.list_box.append(c)
        root.append(self.list_box)

        # Quick Actions Footer
        qa = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10, homogeneous=True)
        qa.add_css_class("nc-card")
        clear_btn = Gtk.Button(label="🧹 Clear All")
        clear_btn.add_css_class("nc-btn")
        clear_btn.connect("clicked", self.clear_all)
        mute_btn = Gtk.ToggleButton(label="🔕 Mute")
        qa.append(clear_btn)
        qa.append(mute_btn)
        root.append(qa)

        self.update_clock()
        GLib.timeout_add_seconds(5, self.update_clock)

    def update_clock(self):
        self.clock_lbl.set_markup(f"<span size='xx-large' weight='bold'>{time.strftime('%H:%M')}</span>")
        self.date_lbl.set_markup(f"<b>{time.strftime('%A')}</b>\n<span size='small' foreground='#a4a0b8'>{time.strftime('%d %b %Y')}</span>")
        return True

    def clear_all(self, _btn):
        child = self.list_box.get_first_child()
        while child:
            nxt = child.get_next_sibling()
            self.list_box.remove(child)
            child = nxt
        empty = Gtk.Label(label="All caught up — zero unread notifications.")
        empty.add_css_class("muted")
        self.list_box.append(empty)


class NotificationCenterApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.aetheros.notifications", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        win = self.props.active_window or NotificationCenterWindow(self)
        win.present()


if __name__ == "__main__":
    app = NotificationCenterApp()
    app.run(None)

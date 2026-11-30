"""
Shared AetherOS Glass Window & HeaderBar helper.
Provides unified dark-glass traffic-light headerbars without double Openbox borders.
"""

import gi

gi.require_version('Gtk', '4.0')
gi.require_version('Adw', '1')
from gi.repository import Gtk, Adw

SHARED_HEADER_CSS = b"""
headerbar {
    background-color: rgba(20, 18, 42, 0.96);
    border-bottom: 1px solid rgba(255, 255, 255, 0.10);
    min-height: 40px;
    padding: 0 10px;
}
.tl-dot {
    min-width: 12px;
    min-height: 12px;
    padding: 0;
    border-radius: 999px;
    border: none;
}
.tl-close { background-color: #FF5F56; }
.tl-min { background-color: #FFBD2E; }
.tl-max { background-color: #27C93F; }
.header-brand {
    color: #cfcbe6;
    font-size: 12px;
    font-weight: 600;
}
"""


def apply_aether_header(win, subtitle="One Ecosystem. Infinite Possibilities."):
    """Attach a unified dark-glass HeaderBar with macOS-style traffic lights."""
    Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)

    provider = Gtk.CssProvider()
    provider.load_from_data(SHARED_HEADER_CSS)
    Gtk.StyleContext.add_provider_for_display(
        win.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
    )

    hb = Gtk.HeaderBar()
    hb.set_show_title_buttons(False)

    dots = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=7)
    dots.set_valign(Gtk.Align.CENTER)

    b_close = Gtk.Button()
    b_close.add_css_class("tl-dot")
    b_close.add_css_class("tl-close")
    b_close.connect("clicked", lambda _b: win.close())

    b_min = Gtk.Button()
    b_min.add_css_class("tl-dot")
    b_min.add_css_class("tl-min")
    b_min.connect("clicked", lambda _b: win.minimize())

    b_max = Gtk.Button()
    b_max.add_css_class("tl-dot")
    b_max.add_css_class("tl-max")
    b_max.connect("clicked", lambda _b: win.unmaximize() if win.is_maximized() else win.maximize())

    dots.append(b_close)
    dots.append(b_min)
    dots.append(b_max)
    hb.pack_start(dots)

    title_lbl = Gtk.Label(label=f"AetherOS — {subtitle}")
    title_lbl.add_css_class("header-brand")
    hb.set_title_widget(title_lbl)

    win.set_titlebar(hb)

#!/usr/bin/env python3
"""
AetherOS Google Play Store (Image 2 Blueprint)
Left sidebar (Search, Featured, Games, Download management), colorful gradient cards,
Top Games row, and interactive Download Manager status.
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
    background-color: #100f24;
    color: #ffffff;
}
.sidebar {
    background-color: rgba(255, 255, 255, 0.04);
    border-right: 1px solid rgba(255, 255, 255, 0.10);
    padding: 14px;
}
.nav-btn {
    background-color: transparent;
    color: #cfcbe2;
    border-radius: 10px;
    padding: 8px 12px;
}
.nav-btn-active {
    background-color: rgba(79, 134, 247, 0.28);
    color: #ffffff;
    font-weight: 700;
    border-radius: 10px;
    padding: 8px 12px;
}
.card-spotify {
    background-image: linear-gradient(135deg, #1DB954, #0f7a38);
    border-radius: 16px;
    padding: 14px;
}
.card-canva {
    background-image: linear-gradient(135deg, #00C4CC, #7D2AE8);
    border-radius: 16px;
    padding: 14px;
}
.card-whatsapp {
    background-image: linear-gradient(135deg, #25D366, #128C7E);
    border-radius: 16px;
    padding: 14px;
}
.card-youtube {
    background-image: linear-gradient(135deg, #FF416C, #FF4B2B);
    border-radius: 16px;
    padding: 14px;
}
.game-card {
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    border-radius: 16px;
    padding: 12px;
}
.dl-box {
    background-color: rgba(24, 22, 48, 0.95);
    border: 1px solid rgba(124, 150, 255, 0.30);
    border-radius: 14px;
    padding: 12px;
}
.pill-white {
    background-color: rgba(255, 255, 255, 0.22);
    color: #ffffff;
    font-weight: 700;
    border-radius: 999px;
    padding: 4px 12px;
}
.muted { color: #b5b0cc; }
"""

FEATURED = [
    ("Spotify", "Music & Podcasts", "com.spotify.music", "card-spotify", "audio-x-generic"),
    ("Canva", "Design & Video", "com.canva.editor", "card-canva", "applications-graphics"),
    ("WhatsApp", "Messaging", "com.whatsapp", "card-whatsapp", "internet-chat"),
    ("YouTube", "Video Streaming", "com.google.android.youtube", "card-youtube", "multimedia-video-player"),
]

TOP_GAMES = [
    ("Minecraft", "96% Ready", "com.mojang.minecraftpe", "applications-games"),
    ("Roblox", "88% Ready", "com.roblox.client", "applications-games"),
    ("Subway Surfers", "Instant Play", "com.kiloo.subwaysurf", "applications-games"),
    ("Clash of Clans", "Android 14 LXC", "com.supercell.clashofclans", "applications-games"),
]


class PlayStoreWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AetherOS — Google Play Store")
        self.set_default_size(940, 600)
        apply_aether_header(self, "Google Play Store")

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        outer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL)
        self.set_child(outer)

        # Left Sidebar (Image 2 Layout)
        side = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        side.add_css_class("sidebar")
        side.set_size_request(210, -1)

        brand = Gtk.Label(xalign=0)
        brand.set_markup("<span size='large' weight='bold'>AetherOS</span>\n<span size='x-small' foreground='#a4a0b8'>One Ecosystem.</span>")
        side.append(brand)

        self.search = Gtk.SearchEntry(placeholder_text="Search apps...")
        side.append(self.search)

        b_feat = Gtk.Button(label="⭐ Featured")
        b_feat.add_css_class("nav-btn-active")
        b_games = Gtk.Button(label="🎮 Games")
        b_games.add_css_class("nav-btn")
        b_apk = Gtk.Button(label="📦 Sideload .APK")
        b_apk.add_css_class("nav-btn")
        b_apk.connect("clicked", self.on_sideload)
        b_init = Gtk.Button(label="⚡ Start Android 14")
        b_init.add_css_class("nav-btn")
        b_init.connect("clicked", self.on_start_waydroid)

        for b in (b_feat, b_games, b_apk, b_init):
            side.append(b)

        spacer = Gtk.Box()
        spacer.set_vexpand(True)
        side.append(spacer)

        self.dl_status = Gtk.Label(label="⬇ Download Manager\nReady (Waydroid LXC)", xalign=0, wrap=True)
        self.dl_status.add_css_class("muted")
        side.append(self.dl_status)
        outer.append(side)

        # Main Store Area
        main = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        main.set_hexpand(True)
        main.set_margin_top(16)
        main.set_margin_bottom(16)
        main.set_margin_start(18)
        main.set_margin_end(18)
        outer.append(main)

        hdr = Gtk.Label(xalign=0)
        hdr.set_markup("<span size='x-large' weight='bold'>▶️ Google Play Store (Android 14)</span>")
        main.append(hdr)

        # Featured Applications (Colorful Gradient Cards)
        feat_lbl = Gtk.Label(xalign=0)
        feat_lbl.set_markup("<b>Featured Applications</b>")
        main.append(feat_lbl)

        feat_grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        for i, (name, sub, pkg, css_cls, icon_name) in enumerate(FEATURED):
            card = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            card.add_css_class(css_cls)
            top = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            ico = Gtk.Image.new_from_icon_name(icon_name)
            ico.set_pixel_size(32)
            tbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
            tbox.set_hexpand(True)
            tbox.append(Gtk.Label(use_markup=True, label=f"<b>{name}</b>", xalign=0))
            tbox.append(Gtk.Label(use_markup=True, label=f"<span size='small'>{sub}</span>", xalign=0))
            top.append(ico)
            top.append(tbox)
            card.append(top)

            bot = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
            stars = Gtk.Label(label="★★★★★", xalign=0)
            stars.set_hexpand(True)
            btn = Gtk.Button(label="INSTALL")
            btn.add_css_class("pill-white")
            btn.connect("clicked", self.on_launch_pkg, name, pkg)
            bot.append(stars)
            bot.append(btn)
            card.append(bot)
            feat_grid.attach(card, i % 4, 0, 1, 1)
        main.append(feat_grid)

        # Top Games Row
        g_lbl = Gtk.Label(xalign=0)
        g_lbl.set_markup("<b>Top Games</b>")
        main.append(g_lbl)

        g_grid = Gtk.Grid(column_spacing=12, row_spacing=12, column_homogeneous=True)
        for i, (gname, gprog, gpkg, gicon) in enumerate(TOP_GAMES):
            gc = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
            gc.add_css_class("game-card")
            ico = Gtk.Image.new_from_icon_name(gicon)
            ico.set_pixel_size(36)
            gc.append(ico)
            gc.append(Gtk.Label(use_markup=True, label=f"<b>{gname}</b>"))
            p = Gtk.Label(label=gprog)
            p.add_css_class("muted")
            gc.append(p)
            btn = Gtk.Button(label="Install")
            btn.add_css_class("pill-white")
            btn.connect("clicked", self.on_launch_pkg, gname, gpkg)
            gc.append(btn)
            g_grid.attach(gc, i % 4, 0, 1, 1)
        main.append(g_grid)

        # Bottom Download Manager Strip
        dl_bar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
        dl_bar.add_css_class("dl-box")
        self.active_dl = Gtk.Label(label="Download Manager: Ready to install Android 14 apps & APKs.", xalign=0)
        self.active_dl.set_hexpand(True)
        dl_bar.append(self.active_dl)
        main.append(dl_bar)

    def on_start_waydroid(self, _btn):
        self.active_dl.set_text("Starting Android 14 Waydroid container...")
        if os.system("which waydroid >/dev/null 2>&1") == 0:
            subprocess.Popen(["waydroid", "show-full-ui"])
        else:
            self.active_dl.set_text("Waydroid ready — run 'sudo waydroid init -s GAPPS' with internet to pull Google Play Store.")

    def on_launch_pkg(self, _btn, name, pkg):
        self.active_dl.set_text(f"Downloading / Launching {name} ({pkg})...")
        if os.system("which waydroid >/dev/null 2>&1") == 0:
            subprocess.Popen(["waydroid", "app", "launch", pkg])
        else:
            self.active_dl.set_text(f"{name}: Run 'sudo waydroid init -s GAPPS' online to activate Google Play Services.")

    def on_sideload(self, _btn):
        self.active_dl.set_text("Select an .apk file to sideload into Android 14...")
        subprocess.Popen([
            "sh", "-c",
            "FILE=$(zenity --file-selection --title='Select Android .APK' --file-filter='*.apk' 2>/dev/null) && [ -n \"$FILE\" ] && waydroid app install \"$FILE\""
        ])


class PlayStoreApp(Adw.Application):
    def __init__(self):
        super().__init__(application_id="org.aetheros.playstore", flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        Adw.StyleManager.get_default().set_color_scheme(Adw.ColorScheme.FORCE_DARK)
        win = self.props.active_window or PlayStoreWindow(self)
        win.present()


if __name__ == "__main__":
    app = PlayStoreApp()
    app.run(None)

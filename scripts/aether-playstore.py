#!/usr/bin/env python3
"""
AetherOS Play Store (Concept-Matched Clean UI)
Shows Google Play Services status, 1-click Real Mobile Play Store launch,
and YouTube / WhatsApp / Chrome / APK sideloading.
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
.gms-pill {
    background-color: #2E8B57;
    color: #ffffff;
    font-weight: 700;
    border-radius: 999px;
    padding: 8px 18px;
}
.app-row {
    background-color: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 14px;
    padding: 12px 14px;
}
.row-btn {
    background-color: rgba(255, 255, 255, 0.12);
    color: #ffffff;
    font-weight: 600;
    border-radius: 10px;
    padding: 6px 14px;
}
.row-btn:hover {
    background-color: #4F86F7;
}
.muted { color: #a4a0b8; }
"""

APPS = [
    ("YouTube", "com.google.android.youtube", "multimedia-video-player", "https://youtube.com/@ZeroToBootOfficial"),
    ("WhatsApp", "com.whatsapp", "internet-chat", "https://web.whatsapp.com"),
    ("Chrome", "com.android.chrome", "web-browser", "https://google.com"),
]


class PlayStoreWindow(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="AetherOS Play Store")
        self.set_default_size(400, 520)
        apply_aether_header(self, "Play Store")

        provider = Gtk.CssProvider()
        provider.load_from_data(CSS)
        Gtk.StyleContext.add_provider_for_display(
            self.get_display(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

        root = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14)
        root.set_margin_top(18)
        root.set_margin_bottom(18)
        root.set_margin_start(18)
        root.set_margin_end(18)
        self.set_child(root)

        # Real Google Play Store (Mobile UI) Button
        gms_ready = os.path.exists("/var/lib/waydroid/images/system.img")
        pill_text = "Google Play Services Active — Open Mobile Store" if gms_ready else "Activate Real Google Play Store (Android 14)"
        gms_btn = Gtk.Button(label=pill_text)
        gms_btn.add_css_class("gms-pill")
        gms_btn.set_halign(Gtk.Align.CENTER)
        gms_btn.connect("clicked", lambda _b: subprocess.Popen(["bash", "/usr/local/bin/aether-playstore-launcher.sh"]))
        root.append(gms_btn)

        # App Rows (YouTube, WhatsApp, Chrome)
        for name, pkg, icon_name, web_url in APPS:
            row = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=12)
            row.add_css_class("app-row")

            ico = Gtk.Image.new_from_icon_name(icon_name)
            ico.set_pixel_size(34)
            lbl = Gtk.Label(label=name, xalign=0)
            lbl.set_hexpand(True)

            b_inst = Gtk.Button(label="Install")
            b_inst.add_css_class("row-btn")
            b_inst.connect("clicked", self.on_install, name, pkg)

            b_open = Gtk.Button(label="Open")
            b_open.add_css_class("row-btn")
            b_open.connect("clicked", self.on_open, name, pkg, web_url)

            row.append(ico)
            row.append(lbl)
            row.append(b_inst)
            row.append(b_open)
            root.append(row)

        # Sideload .APK Button
        apk_btn = Gtk.Button(label="📦 Sideload Local .APK File")
        apk_btn.add_css_class("row-btn")
        apk_btn.connect("clicked", self.on_sideload)
        root.append(apk_btn)

        self.status_lbl = Gtk.Label(
            label="Waydroid Android 14 + GAPPS ready." if os.system("which waydroid >/dev/null 2>&1") == 0 else "Install Waydroid GAPPS to run native APKs.",
            xalign=0,
            wrap=True,
        )
        self.status_lbl.add_css_class("muted")
        root.append(self.status_lbl)

    def on_install(self, _btn, name, pkg):
        if os.path.exists("/var/lib/waydroid/images/system.img"):
            self.status_lbl.set_text(f"Opening {name} in Google Play Store...")
            subprocess.Popen(["bash", "/usr/local/bin/aether-playstore-launcher.sh"])
        else:
            self.status_lbl.set_text(f"Click 'Activate Real Google Play Store' above first to download Android 14 + GAPPS.")

    def on_open(self, _btn, name, pkg, web_url):
        if os.path.exists("/var/lib/waydroid/images/system.img"):
            self.status_lbl.set_text(f"Launching {name} (Android 14)...")
            subprocess.Popen(["waydroid", "app", "launch", pkg])
        else:
            self.status_lbl.set_text(f"Opening {name} via Browser (initialize Android 14 above for native app)...")
            subprocess.Popen(["firefox", web_url])

    def on_sideload(self, _btn):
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

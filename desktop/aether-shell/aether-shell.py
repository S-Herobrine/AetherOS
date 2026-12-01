#!/usr/bin/env python3
"""
AetherOS Liquid Glass Desktop Shell Host (WebKit2GTK + Local Action Bridge)
Serves the Liquid Glass UI fullscreen on Linux and executes real OS apps.
"""

import json
import os
import shutil
import subprocess
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

import gi
gi.require_version("Gtk", "3.0")
gi.require_version("WebKit2", "4.1")
from gi.repository import Gtk, WebKit2

SHELL_DIR = os.path.dirname(os.path.abspath(__file__))

COMMANDS = {
    "terminal": ["gnome-terminal"],
    "browser": ["firefox"],
    "youtube": ["firefox", "https://www.youtube.com/@ZeroToBootOfficial"],
    "files": ["python3", "/usr/local/bin/satasos-files.py"],
    "settings": ["python3", "/usr/local/bin/satasos-settings.py"],
    "wine": ["bash", "/usr/local/bin/aether-windows-runner.sh"],
    "macos": ["bash", "/usr/local/bin/aether-macos-runner.sh"],
    "waydroid": ["bash", "/usr/local/bin/aether-playstore-launcher.sh"],
    "apk": [
        "sh", "-c",
        "FILE=$(zenity --file-selection --title='Select Android .APK' --file-filter='*.apk' 2>/dev/null) && [ -n \"$FILE\" ] && waydroid app install \"$FILE\"",
    ],
    "install": ["sudo", "-E", "calamares"],
    "lock": ["sh", "-c", "dm-tool lock || light-locker-command -l || true"],
}


def get_stats():
    try:
        mem = {}
        with open("/proc/meminfo") as f:
            for line in f:
                k, v = line.split(":", 1)
                mem[k.strip()] = int(v.strip().split()[0])
        used_mb = max(0, (mem.get("MemTotal", 1024) - mem.get("MemAvailable", 512)) // 1024)
        ram_str = f"{used_mb} MB"
    except Exception:
        ram_str = "380 MB"

    try:
        cpu_pct = min(99, max(4, int(os.getloadavg()[0] * 25)))
        cpu_str = f"{cpu_pct}%"
    except Exception:
        cpu_str = "12%"

    try:
        du = shutil.disk_usage("/")
        disk_str = f"{du.free // (1024 ** 3)} GB Free"
    except Exception:
        disk_str = "16 GB"

    return {"ram_used": ram_str, "cpu": cpu_str, "disk": disk_str}


class BridgeHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=SHELL_DIR, **kwargs)

    def log_message(self, format, *args):
        pass

    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/logo.png":
            logo_path = "/usr/share/pixmaps/aether-logo.png"
            if os.path.exists(logo_path):
                self.send_response(200)
                self.send_header("Content-Type", "image/png")
                self.end_headers()
                with open(logo_path, "rb") as f:
                    self.wfile.write(f.read())
                return
        if parsed.path == "/run":
            app = parse_qs(parsed.query).get("app", [""])[0]
            cmd = COMMANDS.get(app)
            if cmd:
                subprocess.Popen(cmd)
            self.send_response(200)
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(b"ok")
            return
        if parsed.path == "/stats":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", "*")
            self.end_headers()
            self.wfile.write(json.dumps(get_stats()).encode("utf-8"))
            return
        super().do_GET()


def start_server():
    server = ThreadingHTTPServer(("127.0.0.1", 7777), BridgeHandler)
    server.serve_forever()


def main():
    threading.Thread(target=start_server, daemon=True).start()
    win = Gtk.Window(title="AetherOS Shell")
    win.set_decorated(False)
    win.fullscreen()
    win.connect("destroy", Gtk.main_quit)

    webview = WebKit2.WebView()
    settings = webview.get_settings()
    settings.set_enable_webgl(False)
    webview.load_uri("http://127.0.0.1:7777/index.html")

    win.add(webview)
    win.show_all()
    Gtk.main()


if __name__ == "__main__":
    main()

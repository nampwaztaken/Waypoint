#!/usr/bin/env python3
"""Waypoint: set a test location on your own iPhone. Licence: GPL-3.0-or-later."""
import json, os, subprocess, sys, tempfile, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PORT = 8765
CLI = [sys.executable, "-m", "pymobiledevice3"]
ENV = {**os.environ, "PYTHONUNBUFFERED": "1"}
lock = threading.Lock()
session = None  # the process holding the simulated location

def run(*args, timeout=120):
    p = subprocess.run(CLI + list(args), capture_output=True, text=True, timeout=timeout, env=ENV)
    if p.returncode or " ERROR " in p.stderr:
        raise RuntimeError((p.stderr or p.stdout).strip()[-400:] or "Command failed")
    return p.stdout

def end_session():
    global session
    if session and session.poll() is None:
        session.terminate()
        try: session.wait(8)
        except subprocess.TimeoutExpired: session.kill()
    session = None

def hold(udid, *args):
    """Start a location command and wait until the phone has accepted it."""
    global session
    end_session()
    log = tempfile.NamedTemporaryFile("w+", delete=False)
    session = subprocess.Popen(CLI + ["developer", "dvt", "simulate-location", args[0], "--udid", udid, *args[1:]],
                               stdout=log, stderr=log, env=ENV)
    deadline = time.time() + 60
    while time.time() < deadline:
        text = Path(log.name).read_text(errors="replace")
        if "Press Ctrl+C" in text: return
        if session.poll() is not None or " ERROR " in text: break
        if args[0] == "play" and time.time() > deadline - 50: return  # route still playing
        time.sleep(0.3)
    end_session()
    raise RuntimeError(Path(log.name).read_text(errors="replace").strip()[-400:] or "The iPhone did not respond")

def action(name, d):
    if name == "devices":
        return json.loads(run("usbmux", "list"))
    if name == "quit":
        end_session()
        threading.Timer(0.5, os._exit, [0]).start()
        return {}
    udid = str(d["udid"])
    if name == "prepare":
        run("mounter", "auto-mount", "--udid", udid, timeout=600)
    elif name == "devmode":
        run("amfi", "enable-developer-mode", "--udid", udid, timeout=300)
    elif name == "set":
        lat, lng = float(d["lat"]), float(d["lng"])
        if not (-90 <= lat <= 90 and -180 <= lng <= 180): raise ValueError("Coordinates out of range")
        hold(udid, "set", "--", str(lat), str(lng))
    elif name == "play":
        with tempfile.NamedTemporaryFile("w", suffix=".gpx", delete=False) as f: f.write(d["gpx"])
        hold(udid, "play", f.name)
    elif name == "stop":
        end_session()
        run("developer", "dvt", "simulate-location", "clear", "--udid", udid)
    else:
        raise ValueError("Unknown action")
    return {}

class Handler(BaseHTTPRequestHandler):
    def reply(self, code, body, kind="application/json"):
        self.send_response(code); self.send_header("Content-Type", kind); self.end_headers()
        self.wfile.write(body)
    def local(self):  # refuse requests aimed at this server by other websites
        return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")
    def do_GET(self):
        if self.path != "/" or not self.local(): return self.reply(404, b"{}")
        self.reply(200, Path(__file__).with_name("index.html").read_bytes(), "text/html; charset=utf-8")
    def do_POST(self):
        if not self.local() or self.headers.get("Content-Type") != "application/json": return self.reply(403, b"{}")
        try:
            data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
            with lock: result = action(self.path.strip("/"), data)
            self.reply(200, json.dumps(result).encode())
        except Exception as e:
            self.reply(400, json.dumps({"error": str(e)}).encode())
    def log_message(self, *a): pass

if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", PORT), Handler)
    if sys.platform != "darwin":  # Linux: use the browser
        import webbrowser
        url = f"http://127.0.0.1:{PORT}"
        print(f"Waypoint is running at {url}  (Ctrl+C to quit)")
        webbrowser.open(url)
        try: server.serve_forever()
        except KeyboardInterrupt: pass
        finally: end_session()
        sys.exit()
    import webview  # native macOS window
    threading.Thread(target=server.serve_forever, daemon=True).start()
    webview.create_window("Waypoint", f"http://127.0.0.1:{PORT}", width=1100, height=750, min_size=(800, 600))
    def focus():  # bring the window forward so it accepts clicks and typing
        from AppKit import NSApplication
        from PyObjCTools import AppHelper
        app = NSApplication.sharedApplication()
        icon = Path(__file__).with_name("Waypoint.icns")
        if icon.exists():  # Dock icon while Python is running the window
            from AppKit import NSImage
            AppHelper.callAfter(app.setApplicationIconImage_, NSImage.alloc().initWithContentsOfFile_(str(icon)))
        AppHelper.callAfter(app.setActivationPolicy_, 0)
        AppHelper.callAfter(app.activateIgnoringOtherApps_, True)
    try: webview.start(focus, private_mode=False)  # keeps saved places
    finally: end_session()

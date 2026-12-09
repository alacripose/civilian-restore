#!/usr/bin/env python3
"""Temporary local viewer for the live Steam QR crop written by WSL."""
from __future__ import annotations

import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = os.path.join(HERE, "steam-live.png")
STATIC = os.path.join(HERE, "steam-qr.png")

HTML = b"""<!doctype html>
<html><head><meta charset="utf-8"><title>Steam sign-in QR (live)</title>
<style>
html,body{margin:0;background:#0e1013;color:#d8dee9;font:15px/1.45 system-ui,sans-serif}
main{max-width:760px;margin:0 auto;padding:22px;text-align:center}
h1{font-size:19px;font-weight:600;margin:0 0 6px}
p{margin:6px 0;color:#9aa4b2}
img{width:min(78vw,560px);height:auto;background:#fff;border:12px solid #fff;border-radius:6px;image-rendering:auto;margin:14px 0}
code{color:#c7d2e0}
</style></head><body><main>
<h1>Steam sign-in QR &mdash; live</h1>
<p>Scan with Steam Mobile while signed in as the side account.</p>
<p>This view reloads the latest Steam window capture every 4 seconds; the code shown is current.</p>
<img id="qr" src="/qr.png" alt="Steam sign-in QR">
<p id="note">No password or Steam Guard code is requested here.</p>
<p><code>Xvfb :101 / SteamRT3 / WSL capture loop</code></p>
</main>
<script>
const qr = document.getElementById('qr');
const note = document.getElementById('note');
let failures = 0;
setInterval(() => { qr.src = '/qr.png?t=' + Date.now(); }, 4000);
qr.onerror = () => { failures += 1; note.textContent = 'Waiting for the Steam login window (capture failed ' + failures + ').'; };
qr.onload = () => { failures = 0; note.textContent = 'Live capture OK. No password or Steam Guard code is requested here.'; };
</script></body></html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:  # noqa: N802
        if self.path.startswith("/qr.png"):
            target = LIVE if os.path.isfile(LIVE) else STATIC
            try:
                with open(target, "rb") as fh:
                    data = fh.read()
            except OSError:
                self.send_error(503, "QR window not available")
                return
            self.send_response(200)
            self.send_header("Content-Type", "image/png")
            self.send_header("Cache-Control", "no-store, max-age=0")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)
            return
        if self.path in ("/", "/index.html"):
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Content-Length", str(len(HTML)))
            self.end_headers()
            self.wfile.write(HTML)
            return
        self.send_error(404)

    def log_message(self, fmt: str, *args: object) -> None:
        return


if __name__ == "__main__":
    server = ThreadingHTTPServer(("127.0.0.1", 8790), Handler)
    print("QR live viewer on http://127.0.0.1:8790/", flush=True)
    server.serve_forever()

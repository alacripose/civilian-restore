#!/usr/bin/env python3
"""Serve the existing Steam QR live page over TLS with the desk's own certificate."""
from __future__ import annotations

import ssl
from http.server import ThreadingHTTPServer

import qr_live_server

CERT = "F:/Documents/popit-shell/runlogs/toast/phone-cert.pem"
KEY = "F:/Documents/popit-shell/runlogs/toast/phone-key.pem"
PORT = 8791


def main() -> int:
    server = ThreadingHTTPServer(("127.0.0.1", PORT), qr_live_server.Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(CERT, KEY)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    print(f"QR live viewer on https://127.0.0.1:{PORT}/", flush=True)
    server.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

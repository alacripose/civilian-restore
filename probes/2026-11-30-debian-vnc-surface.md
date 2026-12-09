# Debian desktop through a real VNC viewer

Generated 2026-11-30T07:13:38+00:00.

Digest `blake3:5b5cae2c5ce5c114f2441eb904878566d35800f5a72f23cd7bf169febef97db7`.

State `held`.

Surface class `ssh-tunneled-vnc-auth`.

not claimed: this is a transport class, not a signed package.

- Host process: `3163241 root x11vnc -display:0 -auth /home/alacrity/.Xauthority -rfbport 5900 -localhost -forever -shared -rfbauth /root/.vnc/view.pass -noxdamage -quiet -o /var/log/cua-vnc.log`.
- Host listeners: 2 row(s), loopback only.
- Auth file: `-rw------- 1 root root 8 Nov 30 07:08 /root/.vnc/view.pass`.
- Windows listener owner: {'23820': 'ssh.exe', '10968': 'vncviewer.exe'}.
- Viewer: [{'pid': '10968', 'title': '127.0.0.1::5900 (cua-driver:0) - RealVNC Viewer'}].
- Viewer capture: {'path': 'artifacts/renders/vnc-viewer-live.png', 'bytes': 18769, 'digest': 'blake3:12325015d0dc4742d35f2563dec135afa7890ffac9846c81c4e2bb1c5f330a2f', 'viewer_pid': '10968', 'viewer_title': '127.0.0.1::5900 (cua-driver:0) - RealVNC Viewer'}.

## Refusals

- none

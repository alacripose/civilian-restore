# Secure access to the Debian desktop (RealVNC Viewer)

Status 2026-11-30.

A RealVNC Viewer window is open on the Windows host, showing the Debian `:0` desktop

through an SSH tunnel, and.

Both the window and the tunnel are **detached from the agent harness**, they

keep running when the harness closes.

## How to open or keep it open

```powershell
powershell -NoProfile -ExecutionPolicy Bypass -File runlogs/driver/keep-viewer-alive.ps1
```

It is idempotent.

If the tunnel is already listening and the viewer is already running, it leaves them

alone.

It:

1.

copies the ssh identity to `%LOCALAPPDATA%\civilian-vnc\id_ed25519` (read-only ACL) so `%TEMP%`

cleanup cannot break the tunnel.

2.

verifies the Debian host key with `ssh-keyscan` + `ssh-keygen` and refuses to continue if it is not

`SHA256:lUZdjXP7v0OUR+c5q5ifXJ116VF+Wh3YR1EXIEdqKZw`.

3.

starts `ssh` and `vncviewer` through WMI `Win32_Process.Create`, so their parent is `WmiPrvSE.exe`

rather than the harness, closing the harness cannot take them down, and.

No system service or

scheduled task is created.

4.

reports the listener, the established session and the process owners.

`runlogs/driver/open_tls_viewer.ps1` now just calls it.

Closing the window ends the viewer.

closing the

ssh process ends the tunnel.

Neither needs the harness to stay open.

## What the connection is

- **Server:** TigerVNC 1.15 (`x0vncserver`, systemd unit `x0vncserver.service`, survives reboots) serving

the live `:0` LXQt session on `127.0.0.1:5900` only (`-localhost yes`), `VncAuth` password file

`/root/.vnc/view.pass` (0600).

It replaced x11vnc 0.9.17 / `cua-vnc.service`, which is stopped and

disabled.
- **Transport:** SSH, pinned to the Debian host key above.
- **Viewer:** RealVNC Viewer 7.15.1, saved connection

`%APPDATA%\RealVNC\VNC Viewer\connections\cua-driver-tls.vnc` (`Host=127.0.0.1`, `Port=5900`).

Window title: `127.0.0.1 (cua-driver:0) - RealVNC Viewer` (`artifacts/renders/windows-viewer-alive.jpg`).

## Why the Viewer does not use TLS directly

An internal CA signed an Ed25519 server certificate for this host (SANs `cua-driver`,

`192.168.0.15`, `127.0.0.1`.

SHA-256 `96:BD:AC:0B:…:6D:D5`), and a TigerVNC client negotiated `X509Vnc`

against it: `TLS: EdDSA (Ed25519)`, `signed using EdDSA-Ed25519`, pin

`6QA+CofSBhbdBsM5nBSptPO5/5+PFJ9Kf89R3Cr1dnQ=`.

RealVNC Viewer 7.15.1 refuses that transport in its own

words:

> Unable to connect to the remote device using your chosen security setting. Either upgrade RealVNC
> Server to a more recent version from RealVNC, or select a weaker level of encryption.

The free Viewer only accepts RealVNC Server's own encryption, so.

Serving TLS directly to it would need

RealVNC Server on the Debian host plus a RealVNC account, an owner-gated install.

The signed transport

is therefore the SSH tunnel, and the certificate stays available for any TigerVNC-compatible client

(switch the unit to `-SecurityTypes X509Vnc,TLSVnc -X509Key /root/.vnc/tls/server-key.pem

-X509Cert /root/.vnc/tls/server-cert.pem -localhost no`).

If this access ever becomes a system-level service rather than a detached user process, it is a family

surface and needs the dual signature that `popit-shell/tools/cua_devkit/surface.py` enforces

(`surface-not-dual-signed`).

That is deliberately not claimed here.

## Exposure

- nftables accepts only `tcp/22`. the temporary `tcp dport 5900 accept` used for the TLS test was removed.
- No VNC port is reachable from the LAN. VNC traffic only exists inside the SSH tunnel.
- The internal CA key and server key live under `/root/.vnc/tls` (0600) and are not committed.

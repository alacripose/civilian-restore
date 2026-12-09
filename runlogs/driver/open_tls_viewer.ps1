# Opens the RealVNC window on the saved connection. Delegates to keep-viewer-alive.ps1 so the tunnel
# and the window are started detached from the harness and are never killed with it.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
& (Join-Path $here "keep-viewer-alive.ps1")

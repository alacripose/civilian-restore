# Secure tunnel for the Debian desktop: RealVNC Viewer connects to 127.0.0.1::5900 over SSH.
# The transport is the SSH host key below; if ssh reports a different key, stop and check the host.
param(
  [string]$Host_ = "192.168.0.15",
  [string]$Key = "C:\Users\ala\AppData\Local\Temp\civilian-vnc\id_ed25519",
  [string]$KnownGoodFingerprint = "SHA256:lUZdjXP7v0OUR+c5q5ifXJ116VF+Wh3YR1EXIEdqKZw"
)
$ErrorActionPreference = "Stop"
if (-not (Test-Path $Key)) { throw "ssh key missing: $Key" }

$scan = & ssh-keyscan -t ed25519 $Host_ 2>$null
if (-not $scan) { throw "cannot read the host key from $Host_" }
$tmp = New-TemporaryFile
$scan | Set-Content -Path $tmp -Encoding ascii
$actual = (& ssh-keygen -lf $tmp) -replace '\s+', ' '
Remove-Item $tmp -Force
if ($actual -notlike "*$KnownGoodFingerprint*") {
  throw "host key changed: $actual (expected $KnownGoodFingerprint)"
}
Write-Host "host key verified: $KnownGoodFingerprint"

# keep the tunnel in the foreground of this window so closing it closes the tunnel
& ssh -N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 `
      -o StrictHostKeyChecking=accept-new -L 127.0.0.1:5900:127.0.0.1:5900 `
      -i $Key ("root@" + $Host_)

param(
  [string]$Host_ = "192.168.0.15",
  [string]$Key = "C:\Users\ala\AppData\Local\Temp\civilian-vnc\id_ed25519",
  [string]$Fingerprint = "SHA256:lUZdjXP7v0OUR+c5q5ifXJ116VF+Wh3YR1EXIEdqKZw",
  [switch]$Restart
)
$ErrorActionPreference = "Stop"

$stable = Join-Path $env:LOCALAPPDATA "civilian-vnc"
New-Item -ItemType Directory -Force -Path $stable | Out-Null
$stableKey = Join-Path $stable "id_ed25519"
if (-not (Test-Path $stableKey)) {
  if (-not (Test-Path $Key)) { throw "ssh key missing: $Key" }
  Copy-Item $Key $stableKey
  icacls $stableKey /inheritance:r /grant:r "$($env:USERNAME):R" | Out-Null
}

$scan = & ssh-keyscan -t ed25519 $Host_ 2>$null
if (-not $scan) { throw "cannot read the host key from $Host_" }
$tmp = New-TemporaryFile
$scan | Set-Content -Path $tmp -Encoding ascii
$actual = (& ssh-keygen -lf $tmp) -replace '\s+', ' '
Remove-Item $tmp -Force
if ($actual -notlike "*$Fingerprint*") { throw "host key changed: $actual" }
Write-Host "host key verified: $Fingerprint"

# Both processes are created by WMI, so their parent is WmiPrvSE and closing the harness cannot kill
# them. ssh is started inside a hidden PowerShell so no console window appears on the desktop.
function Start-Detached([string]$CommandLine, [string]$Label) {
  $result = Invoke-CimMethod -ClassName Win32_Process -MethodName Create -Arguments @{ CommandLine = $CommandLine }
  if ($result.ReturnValue -ne 0) { throw "$Label failed to start: $($result.ReturnValue)" }
  Write-Host "$Label pid $($result.ProcessId)"
  return [int]$result.ProcessId
}

$ourSsh = Get-CimInstance Win32_Process -Filter "Name='ssh.exe'" |
  Where-Object { $_.CommandLine -like "*5900:127.0.0.1:5900*" }
$viewerProcs = Get-Process vncviewer -ErrorAction SilentlyContinue

if ($Restart) {
  if ($ourSsh) { $ourSsh | ForEach-Object { Stop-Process -Id $_.ProcessId -Force -ErrorAction SilentlyContinue } }
  $viewerProcs | Stop-Process -Force -ErrorAction SilentlyContinue
  Start-Sleep -Seconds 2
  $ourSsh = @()
  $viewerProcs = @()
}

if (-not $ourSsh) {
  $sshArgs = "-N -o ExitOnForwardFailure=yes -o ServerAliveInterval=30 -o ServerAliveCountMax=3 " +
             "-o StrictHostKeyChecking=accept-new -L 127.0.0.1:5900:127.0.0.1:5900 " +
             "-i `"$stableKey`" root@$Host_"
  $wrapper = "powershell.exe -NoProfile -WindowStyle Hidden -Command `"& 'C:\Windows\System32\OpenSSH\ssh.exe' $sshArgs`""
  $sshPid = Start-Detached $wrapper "tunnel"
  Start-Sleep -Seconds 5
} else {
  $sshPid = $ourSsh[0].ProcessId
  Write-Host "tunnel already running (pid $sshPid)"
}

$conn = Join-Path $env:APPDATA "RealVNC\VNC Viewer\connections\cua-driver-tls.vnc"
$viewerExe = "C:\Program Files\RealVNC\VNC Viewer\vncviewer.exe"
if (-not (Get-Process vncviewer -ErrorAction SilentlyContinue)) {
  $viewerPid = Start-Detached ("`"$viewerExe`" `"$conn`"") "viewer"
  Start-Sleep -Seconds 6
} else {
  $viewerPid = (Get-Process vncviewer | Select-Object -First 1).Id
  Write-Host "viewer already running (pid $viewerPid)"
}

Write-Host "== listening"
Get-NetTCPConnection -LocalPort 5900 -State Listen -ErrorAction SilentlyContinue |
  Select-Object LocalAddress, LocalPort, OwningProcess | Format-Table -AutoSize
Write-Host "== session"
Get-NetTCPConnection -RemotePort 5900 -ErrorAction SilentlyContinue |
  Where-Object { $_.State -eq "Established" } |
  Select-Object LocalPort, RemotePort, State | Format-Table -AutoSize
Write-Host "== owners (WmiPrvSE = detached from the harness)"
Get-CimInstance Win32_Process -Filter "Name='ssh.exe' OR Name='vncviewer.exe' OR Name='powershell.exe'" |
  Where-Object { $_.CommandLine -like "*5900:127.0.0.1:5900*" -or $_.Name -eq "vncviewer.exe" } |
  ForEach-Object {
    $parent = (Get-CimInstance Win32_Process -Filter "ProcessId=$($_.ParentProcessId)" -ErrorAction SilentlyContinue).Name
    [pscustomobject]@{ Id = $_.ProcessId; Name = $_.Name; Parent = $parent }
  } | Format-Table -AutoSize

$record = [ordered]@{
  at        = (Get-Date).ToUniversalTime().ToString("yyyy-MM-ddTHH:mm:ssZ")
  sshPid    = $sshPid
  viewerPid = $viewerPid
  hostKey   = $Fingerprint
  listening = [bool](Get-NetTCPConnection -LocalPort 5900 -State Listen -ErrorAction SilentlyContinue)
  session   = [bool](Get-NetTCPConnection -RemotePort 5900 -State Established -ErrorAction SilentlyContinue)
}
$record | ConvertTo-Json | Set-Content -Path (Join-Path $stable "pids.json") -Encoding ascii
Write-Host ("recorded " + (Join-Path $stable "pids.json"))

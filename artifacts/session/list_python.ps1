Get-CimInstance Win32_Process -Filter "Name like 'python%'" |
  Select-Object ProcessId, CommandLine |
  ForEach-Object { "$($_.ProcessId) :: $($_.CommandLine)" }

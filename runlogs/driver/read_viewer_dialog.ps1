Add-Type -AssemblyName UIAutomationClient
Add-Type -AssemblyName UIAutomationTypes

$proc = Get-Process vncviewer -ErrorAction SilentlyContinue | Select-Object -First 1
if (-not $proc) { "no viewer process"; exit 0 }

$root = [System.Windows.Automation.AutomationElement]::RootElement
$children = $root.FindAll([System.Windows.Automation.TreeScope]::Children,
  [System.Windows.Automation.Condition]::TrueCondition)
$texts = New-Object System.Collections.Generic.List[string]
foreach ($win in $children) {
  if ($win.Current.ProcessId -ne $proc.Id) { continue }
  $texts.Add("WINDOW: " + $win.Current.Name)
  $all = $win.FindAll([System.Windows.Automation.TreeScope]::Descendants,
    [System.Windows.Automation.Condition]::TrueCondition)
  foreach ($el in $all) {
    $name = $el.Current.Name
    if ([string]::IsNullOrWhiteSpace($name)) { continue }
    $texts.Add($el.Current.ControlType.ProgrammaticName + " :: " + $name)
  }
}
$texts | Select-Object -Unique

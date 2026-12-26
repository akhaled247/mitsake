$ErrorActionPreference = 'Stop'
$runtime = Join-Path $PSScriptRoot 'runtime'
$pidFile = Join-Path $runtime 'server.pid'
if (-not (Test-Path $pidFile)) { Write-Output 'No dashboard pid file found.'; exit 0 }
$procId = [int](Get-Content $pidFile | Select-Object -First 1)
$p = Get-CimInstance Win32_Process -Filter "ProcessId=$procId" -ErrorAction SilentlyContinue
if ($p -and $p.CommandLine -match 'observability\\server\.py') {
  Stop-Process -Id $procId -Force
  Write-Output "Stopped dashboard pid $procId"
} elseif ($p) {
  Write-Output "PID $procId is not the dashboard server (identity mismatch); refusing to stop."
  exit 1
} else {
  Write-Output "Dashboard process $procId not running."
}
Remove-Item $pidFile -ErrorAction SilentlyContinue

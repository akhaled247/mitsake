$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$py = Join-Path $root 'mitsake\.venv\Scripts\python.exe'
$script = Join-Path $PSScriptRoot 'server.py'
$runtime = Join-Path $PSScriptRoot 'runtime'
New-Item -ItemType Directory -Force -Path $runtime | Out-Null
$pidFile = Join-Path $runtime 'server.pid'
try {
  $h = Invoke-RestMethod -Uri 'http://127.0.0.1:8787/api/health' -TimeoutSec 2
  if ($h.status -in @('ok','degraded')) { Write-Output 'Dashboard already running at http://127.0.0.1:8787'; exit 0 }
} catch {}
if (Test-Path $pidFile) {
  $old = [int](Get-Content $pidFile -ErrorAction SilentlyContinue)
  $p = Get-CimInstance Win32_Process -Filter "ProcessId=$old" -ErrorAction SilentlyContinue
  if ($p -and $p.CommandLine -match 'observability\\server\.py') { Write-Output "Dashboard process $old exists but health check failed; run stop_dashboard.ps1 first."; exit 1 }
  Remove-Item $pidFile -ErrorAction SilentlyContinue
}
if ($env:OPENCODE_SESSION_ID) { $env:OBSERVABILITY_HARNESS_SESSION_ID = $env:OPENCODE_SESSION_ID }
$stdout = Join-Path $runtime 'server.log'
$stderr = Join-Path $runtime 'server.err.log'
$proc = Start-Process -FilePath $py -ArgumentList @($script, '--host', '127.0.0.1', '--port', '8787') -WorkingDirectory $root -WindowStyle Hidden -RedirectStandardOutput $stdout -RedirectStandardError $stderr -PassThru
for ($i = 0; $i -lt 20; $i++) {
  Start-Sleep -Milliseconds 500
  try {
    $h = Invoke-RestMethod -Uri 'http://127.0.0.1:8787/api/health' -TimeoutSec 2
    if ($h.status -in @('ok','degraded')) {
      $realPid = if (Test-Path $pidFile) { (Get-Content $pidFile | Select-Object -First 1) } else { $proc.Id }
      Write-Output "Dashboard started (pid $realPid): http://127.0.0.1:8787"
      Write-Output "Health: http://127.0.0.1:8787/api/health"
      exit 0
    }
  } catch {}
}
Write-Output 'Dashboard did not become healthy; check observability\runtime\server.err.log'
exit 1

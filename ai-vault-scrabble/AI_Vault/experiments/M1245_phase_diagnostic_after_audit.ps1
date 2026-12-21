param([switch]$ValidateOnly)

$ErrorActionPreference = 'Stop'
$root = 'C:\GitHub\scrabble'
$exp = Join-Path $root 'ai-vault-scrabble\AI_Vault\experiments'
$launchRecordPath = Join-Path $exp 'M1245_launch.process.json'
$launchScript = Join-Path $exp 'M1245_launch_after_M1243.ps1'
$panelPath = Join-Path $exp 'M1245_macondo_elite_panel.json'
$turnsPath = Join-Path $exp 'M1245_macondo_elite_turns.jsonl'
$auditPath = Join-Path $exp 'M1245_macondo_elite_audit.json'
$diagnosticPath = Join-Path $exp 'M1245_phase_contribution_diagnostic.json'
$statusPath = Join-Path $exp 'M1245_phase_diagnostic_after_audit.process.json'
$python = Join-Path $root 'mitsake\.venv\Scripts\python.exe'
$analysisScript = Join-Path $root 'mitsake\scripts\m1245_phase_contribution_diagnostic.py'

function Write-Status($stage, $details = @{}) {
    $record = [ordered]@{
        experiment = 'M1245'
        diagnostic = 'bag_phase_contribution'
        stage = $stage
        updated_local = (Get-Date).ToString('o')
        watcher_pid = $PID
    }
    foreach ($key in $details.Keys) { $record[$key] = $details[$key] }
    $record | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $statusPath -Encoding utf8
}

function Get-LivePanelLauncher {
    $record = Get-Content -LiteralPath $launchRecordPath -Raw | ConvertFrom-Json
    $proc = Get-CimInstance Win32_Process -Filter "ProcessId = $($record.launcher_pid)" -ErrorAction SilentlyContinue
    if ($null -ne $proc -and $proc.CommandLine -like "*$launchScript*") { return $proc }
    return $null
}

try {
    if (-not (Test-Path -LiteralPath $launchRecordPath)) { throw 'M1245 launch process record is missing' }
    $launch = Get-Content -LiteralPath $launchRecordPath -Raw | ConvertFrom-Json
    if ($launch.experiment -ne 'M1245') { throw 'unexpected panel launch record' }
    if (Test-Path -LiteralPath $diagnosticPath) { throw 'phase diagnostic output already exists' }
    $live = Get-LivePanelLauncher
    if ($ValidateOnly) {
        Write-Output "M1245 phase diagnostic preflight passed; panel launcher is $(if ($null -eq $live) { 'not live' } else { 'live' }); no files changed."
        exit 0
    }

    Write-Status 'waiting_for_panel_audit' @{ panel_launcher_pid = $launch.launcher_pid }
    while ($null -ne (Get-LivePanelLauncher)) { Start-Sleep -Seconds 20 }
    $launch = Get-Content -LiteralPath $launchRecordPath -Raw | ConvertFrom-Json
    if ($launch.stage -ne 'audit_complete' -or $launch.audit_stage -ne 'integrity_pass_strength_summary_complete') {
        Write-Status 'diagnostic_skipped_no_integrity_pass' @{ panel_stage = $launch.stage; audit_stage = $launch.audit_stage }
        exit 0
    }
    foreach ($path in @($panelPath, $turnsPath, $auditPath)) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "required audited input missing: $path" }
    }
    if (Test-Path -LiteralPath $diagnosticPath) { throw 'phase diagnostic output appeared while waiting' }
    $audit = Get-Content -LiteralPath $auditPath -Raw | ConvertFrom-Json
    if ($audit.stage -ne 'integrity_pass_strength_summary_complete') { throw 'M1245 audit file does not contain the required pass' }

    $started = (Get-Date).ToString('o')
    & $python $analysisScript --panel $panelPath --turns $turnsPath --audit $auditPath --out $diagnosticPath
    $exitCode = $LASTEXITCODE
    if ($exitCode -ne 0) { throw "phase diagnostic exited $exitCode" }
    $result = Get-Content -LiteralPath $diagnosticPath -Raw | ConvertFrom-Json
    if ($result.stage -ne 'descriptive_bag_phase_accounting_no_strength_inference' -or $result.game_count -ne 200) {
        throw 'phase diagnostic output is incomplete or has unexpected inference scope'
    }
    Write-Status 'diagnostic_complete_no_strength_inference' @{ started = $started; output = $diagnosticPath; games = 200 }
}
catch {
    Write-Status 'diagnostic_runner_failed' @{ error = $_.Exception.Message }
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}

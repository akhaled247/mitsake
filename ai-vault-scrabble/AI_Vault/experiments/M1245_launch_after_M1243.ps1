param([switch]$ValidateOnly)

$ErrorActionPreference = 'Stop'
$root = 'C:\GitHub\scrabble'
$exp = Join-Path $root 'ai-vault-scrabble\AI_Vault\experiments'
$freezePath = Join-Path $exp 'M1245_source_freeze.json'
$ledgerPath = Join-Path $root 'docs\plan\benchmark-seeds.md'
$gatePath = Join-Path $exp 'M1243_fit_retry_gate.process.json'
$gateFailurePath = Join-Path $exp 'M1243_fit_retry_gate_failure.json'
$gateResultPath = Join-Path $exp 'M1243_heldout_eval_retry.process.json'
$launchRecord = Join-Path $exp 'M1245_launch.process.json'
$panelScript = Join-Path $root 'mitsake\scripts\ex043_macondo_panel.py'
$auditScript = Join-Path $root 'mitsake\scripts\m1245_macondo_elite_audit.py'
$python = Join-Path $root 'mitsake\.venv\Scripts\python.exe'
$gateScript = Join-Path $exp 'M1243_fit_retry_gate.ps1'

function Write-LaunchRecord($stage, $details = @{}) {
    $record = [ordered]@{
        experiment = 'M1245'
        stage = $stage
        updated_local = (Get-Date).ToString('o')
        launcher_pid = $PID
    }
    foreach ($key in $details.Keys) { $record[$key] = $details[$key] }
    $record | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $launchRecord -Encoding utf8
}

function Get-GateProcess {
    $gate = Get-Content -LiteralPath $gatePath -Raw | ConvertFrom-Json
    $candidate = Get-CimInstance Win32_Process -Filter "ProcessId = $($gate.pid)" -ErrorAction SilentlyContinue
    if ($null -ne $candidate -and $candidate.CommandLine -like "*$gateScript*") { return $candidate }
    return $null
}

try {
    if (-not (Test-Path -LiteralPath $freezePath)) { throw 'M1245 source freeze is missing' }
    $freeze = Get-Content -LiteralPath $freezePath -Raw | ConvertFrom-Json
    if ($freeze.experiment -ne 'M1245' -or $freeze.matchup.games -ne 200 -or $freeze.matchup.seed_start -ne 20302211 -or $freeze.matchup.seed_end -ne 20302310) {
        throw 'M1245 source freeze identity or matchup mismatch'
    }
    foreach ($item in $freeze.files) {
        $path = [IO.Path]::GetFullPath((Join-Path $root $item.path))
        if (-not $path.StartsWith(($root.TrimEnd('\') + '\'), [StringComparison]::OrdinalIgnoreCase)) {
            throw "source freeze path escapes repository: $($item.path)"
        }
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "frozen file missing: $($item.path)" }
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLowerInvariant()
        if ($actual -ne $item.sha256.ToLowerInvariant()) { throw "frozen file hash mismatch: $($item.path)" }
    }

    $outputs = @(
        (Join-Path $exp 'M1245_macondo_elite_panel.json'),
        (Join-Path $exp 'M1245_macondo_elite_progress.jsonl'),
        (Join-Path $exp 'M1245_macondo_elite_turns.jsonl'),
        (Join-Path $exp 'M1245_macondo_elite_audit.json'),
        (Join-Path $exp 'M1245_macondo_elite_stdout.log'),
        (Join-Path $exp 'M1245_macondo_elite_stderr.log'),
        (Join-Path $exp 'M1245_macondo_elite_audit_stdout.log'),
        (Join-Path $exp 'M1245_macondo_elite_audit_stderr.log')
    )
    foreach ($path in $outputs) { if (Test-Path -LiteralPath $path) { throw "M1245 output path already exists: $path" } }

    $ledger = [IO.File]::ReadAllText($ledgerPath)
    $reservedPattern = '(?m)^\| 20302211 \| 100 \| 20302310 \| RESERVED_NOT_INVOKED \|.*$'
    $reservedMatches = [regex]::Matches($ledger, $reservedPattern)
    if ($reservedMatches.Count -ne 1) { throw "expected one exact M1245 RESERVED_NOT_INVOKED row; found $($reservedMatches.Count)" }

    $gate = Get-Content -LiteralPath $gatePath -Raw | ConvertFrom-Json
    if ($gate.experiment -ne 'M1243' -or $gate.stage -ne 'fit_retry_gate_waiting') { throw 'unexpected M1243 gate identity/state' }
    $liveGate = Get-GateProcess
    if ($ValidateOnly) {
        Write-Output "M1245 preflight passed; M1243 gate is $(if ($null -eq $liveGate) { 'not live' } else { 'live' }); seed remains RESERVED_NOT_INVOKED; no files changed."
        exit 0
    }

    Write-LaunchRecord 'waiting_for_m1243_gate' @{ m1243_gate_pid = $gate.pid; seed_block = '20302211-20302310' }
    while ($null -ne (Get-GateProcess)) { Start-Sleep -Seconds 20 }
    if (-not (Test-Path -LiteralPath $gateResultPath) -and -not (Test-Path -LiteralPath $gateFailurePath)) {
        throw 'M1243 gate process ended without a terminal evaluation or failure record'
    }

    # Recheck all mutable preflight conditions immediately before consuming the registered block.
    foreach ($item in $freeze.files) {
        $path = [IO.Path]::GetFullPath((Join-Path $root $item.path))
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $path).Hash.ToLowerInvariant()
        if ($actual -ne $item.sha256.ToLowerInvariant()) { throw "source changed while waiting: $($item.path)" }
    }
    foreach ($path in $outputs) { if (Test-Path -LiteralPath $path) { throw "M1245 output appeared while waiting: $path" } }
    $ledger = [IO.File]::ReadAllText($ledgerPath)
    $reservedMatches = [regex]::Matches($ledger, $reservedPattern)
    if ($reservedMatches.Count -ne 1) { throw 'M1245 seed reservation changed while waiting' }

    $invokedRow = $reservedMatches[0].Value -replace '\| RESERVED_NOT_INVOKED \|', '| INVOKED_RETIRED |'
    $updatedLedger = $ledger.Substring(0, $reservedMatches[0].Index) + $invokedRow + $ledger.Substring($reservedMatches[0].Index + $reservedMatches[0].Length)
    $ledgerBytes = [IO.File]::ReadAllBytes($ledgerPath)
    $hadUtf8Bom = $ledgerBytes.Length -ge 3 -and $ledgerBytes[0] -eq 0xEF -and $ledgerBytes[1] -eq 0xBB -and $ledgerBytes[2] -eq 0xBF
    [IO.File]::WriteAllText($ledgerPath, $updatedLedger, [Text.UTF8Encoding]::new($hadUtf8Bom))
    Write-LaunchRecord 'seed_block_invoked_retired' @{ m1243_gate_terminal = $true; seed_block = '20302211-20302310' }

    $arguments = @($freeze.invocation_argument_vector)
    $panelProcess = Start-Process -FilePath $python -ArgumentList (@((Join-Path $root 'mitsake\scripts\ex043_macondo_panel.py')) + $arguments) -WorkingDirectory (Join-Path $root 'mitsake') -RedirectStandardOutput (Join-Path $exp 'M1245_macondo_elite_stdout.log') -RedirectStandardError (Join-Path $exp 'M1245_macondo_elite_stderr.log') -PassThru -WindowStyle Hidden
    Write-LaunchRecord 'panel_running' @{ panel_pid = $panelProcess.Id; seed_block = '20302211-20302310' }
    $panelProcess.WaitForExit()
    if ($panelProcess.ExitCode -ne 0) {
        Write-LaunchRecord 'panel_incomplete_invoked_retired' @{ panel_pid = $panelProcess.Id; panel_exit_code = $panelProcess.ExitCode; seed_block = '20302211-20302310' }
        exit $panelProcess.ExitCode
    }

    $auditArguments = @($freeze.audit_command_vector)
    & $python $auditScript @auditArguments 1> (Join-Path $exp 'M1245_macondo_elite_audit_stdout.log') 2> (Join-Path $exp 'M1245_macondo_elite_audit_stderr.log')
    $auditExit = $LASTEXITCODE
    $audit = Get-Content -LiteralPath (Join-Path $exp 'M1245_macondo_elite_audit.json') -Raw | ConvertFrom-Json
    $stage = if ($audit.stage -eq 'integrity_pass_strength_summary_complete' -and $auditExit -eq 0) { 'audit_complete' } else { 'audit_integrity_failed_no_inference' }
    Write-LaunchRecord $stage @{ panel_pid = $panelProcess.Id; panel_exit_code = 0; audit_exit_code = $auditExit; audit_stage = $audit.stage; seed_block = '20302211-20302310' }
    exit $auditExit
}
catch {
    Write-LaunchRecord 'launch_preflight_or_execution_failed' @{ error = $_.Exception.Message }
    [Console]::Error.WriteLine($_.Exception.Message)
    exit 1
}

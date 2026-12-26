$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$exp = $PSScriptRoot
$py = Join-Path $repo 'mitsake\.venv\Scripts\python.exe'
$freezePath = Join-Path $exp 'M1375_source_freeze.json'
$statusPath = Join-Path $exp 'M1375_live_status.json'
$screen = Join-Path $repo 'mitsake\scripts\m1375_root_action_transfer.py'

function Save-Status([string]$Stage, [string]$Detail) {
    [ordered]@{experiment='M1375';stage=$Stage;detail=$Detail;updated=(Get-Date).ToString('o')} |
        ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $statusPath -Encoding utf8
}

function Verify-Freeze {
    $freeze = Get-Content -LiteralPath $freezePath -Raw | ConvertFrom-Json
    foreach ($entry in $freeze.source_sha256.PSObject.Properties) {
        if (-not (Test-Path -LiteralPath $entry.Name)) { throw "frozen input missing: $($entry.Name)" }
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $entry.Name).Hash.ToLower()
        if ($actual -ne $entry.Value) { throw "frozen input changed: $($entry.Name)" }
    }
}

function Run-Step([string]$Stage, [string[]]$Arguments, [string]$LogName) {
    Verify-Freeze
    Save-Status $Stage ('running ' + $LogName)
    $log = Join-Path $exp $LogName
    & $py @Arguments *> $log
    if ($LASTEXITCODE -ne 0) { throw "$Stage failed with exit code $LASTEXITCODE; see $LogName" }
}

try {
    if (-not (Test-Path -LiteralPath (Join-Path $exp 'M1375_root_action_transfer_preregistration.md'))) {
        throw 'M1375 preregistration is missing'
    }
    Verify-Freeze

    $smoke = Join-Path $exp 'M1375_registered_smoke.json'
    Run-Step 'ACTIVATION_SMOKE' @($screen,'--mode','pilot','--seed-start','137519998','--games','1','--output',$smoke) 'M1375_registered_smoke.log'
    $smokeResult = Get-Content -LiteralPath $smoke -Raw | ConvertFrom-Json
    if ($smokeResult.eligible_roots -ne 1) { throw 'activation smoke did not produce exactly one eligible root' }

    $pilot = Join-Path $exp 'M1375_pilot.json'
    Run-Step 'OUTCOME_BLIND_PILOT' @($screen,'--mode','pilot','--seed-start','137510000','--games','24','--output',$pilot) 'M1375_pilot.log'
    $pilotResult = Get-Content -LiteralPath $pilot -Raw | ConvertFrom-Json
    if (-not $pilotResult.pilot_gate_pass) {
        Save-Status 'PILOT_STOP' 'Outcome-blind pilot failed its frozen advance gate; no terminal outcomes were opened.'
        exit 0
    }

    $main = Join-Path $exp 'M1375_results.json'
    Run-Step 'PAIRED_TERMINAL_CONFIRMATION' @($screen,'--mode','confirm','--seed-start','137520000','--games','96','--output',$main) 'M1375_results.log'
    $result = Get-Content -LiteralPath $main -Raw | ConvertFrom-Json
    if ($result.stage -ne 'paired_terminal_complete') { throw 'confirmation artifact has an unexpected stage' }
    Save-Status 'COMPLETE' 'Frozen paired root-action continuation screen completed.'
} catch {
    Save-Status 'FAILED' $_.Exception.Message
    exit 1
}





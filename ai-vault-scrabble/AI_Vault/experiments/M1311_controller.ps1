$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$tools = Join-Path $engine 'scripts\m1311_panel_tools.py'
$base = 20302948
$statusPath = Join-Path $exp 'M1311_controller_status.json'

function Set-Status([string]$Stage, [string]$Detail) {
    [pscustomobject]@{ experiment = 'M1311'; stage = $Stage; detail = $Detail; updated_utc = (Get-Date).ToUniversalTime().ToString('o') } |
        ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $statusPath -Encoding utf8
}

function Run-Arm([string]$Stem, [bool]$Static) {
    $outs = @("${Stem}_panel.json", "${Stem}_progress.jsonl", "${Stem}_turns.jsonl", "${Stem}_stdout.log", "${Stem}_stderr.log")
    if (@($outs | Where-Object { Test-Path -LiteralPath (Join-Path $exp $_) }).Count) { throw "output collision for $Stem" }
    $args = @(
        '-u', 'scripts/ex043_macondo_panel.py', '--base-seed', "$base", '--games', '16',
        '--seat-swap-pairs', '--preserve-agent-racks',
        '--macondo-dir', 'C:\GitHub\scrabble\.tools\macondo-v1.0.8\unpacked',
        '--macondo-exe', 'C:\GitHub\scrabble\.tools\macondo-v1.0.8\unpacked\macondo-zig.exe',
        '--macondo-opponent', 'macondo-zig-auto', '--opponent-version', 'macondo-zig-v1.0.8+NWL23',
        '--siu-model', 'macondo-tf', '--siu-threads', '4', '--siu-movetime-ms', '2000',
        '--search-workers', '4', '--search-trials', '4', '--search-candidates', '6',
        '--search-rollout-depth', '1', '--search-total-decision-deadline-ms', '2000',
        '--search-decision-deadline-reserve-ms', '20', '--search-cooperative-movegen-deadline',
        '--search-warmup-native', '--include-search-public-views-in-turns',
        '--experiment-id', $Stem,
        '--json-out', (Join-Path $exp "${Stem}_panel.json"),
        '--progress-jsonl-out', (Join-Path $exp "${Stem}_progress.jsonl"),
        '--turn-jsonl-out', (Join-Path $exp "${Stem}_turns.jsonl")
    )
    if ($Static) { $args += @('--search-equity-lead-floor', '1000000') }
    $p = Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $engine -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $exp "${Stem}_stdout.log") `
        -RedirectStandardError (Join-Path $exp "${Stem}_stderr.log") -PassThru
    [pscustomobject]@{ experiment = $Stem; process_id = $p.Id; base_seed = $base; games = 16 } |
        ConvertTo-Json -Compress | Set-Content -LiteralPath (Join-Path $exp "${Stem}_process.json") -Encoding utf8
    Set-Status "${Stem}_RUNNING" "Running $Stem; official outcomes remain unopened."
    Wait-Process -Id $p.Id
    if (!(Test-Path -LiteralPath (Join-Path $exp "${Stem}_panel.json"))) { throw "$Stem did not produce panel JSON" }
    if ((Get-Item -LiteralPath (Join-Path $exp "${Stem}_stderr.log")).Length) { throw "$Stem wrote stderr" }
}

try {
    $freeze = Join-Path $exp 'M1311_source_freeze.json'
    if (!(Test-Path -LiteralPath $freeze)) {
        & $python $tools freeze
        if ($LASTEXITCODE) { throw 'source freeze failed' }
    }
    $frozen = Get-Content -LiteralPath $freeze -Raw | ConvertFrom-Json
    if ($frozen.stage -ne 'FROZEN_BEFORE_OFFICIAL_INVOCATION' -or !$frozen.outputs_absent) { throw 'source freeze invalid' }
    Run-Arm 'M1311_panel_rollout' $false
    Run-Arm 'M1311_panel_static' $true
    Set-Status 'BLIND_AUDIT_RUNNING' 'Both official arms complete; only outcome-excluding audits are running.'
    & $python $tools audit 'M1311_panel_rollout' $base 8 none
    if ($LASTEXITCODE) { throw 'rollout blind audit failed' }
    & $python $tools audit 'M1311_panel_static' $base 8 1000000
    if ($LASTEXITCODE) { throw 'static blind audit failed' }
    Set-Status 'ANALYZING' 'Both blind integrity audits passed; paired analysis is permitted.'
    & $python $tools analyze 'M1311_panel_rollout' 'M1311_panel_static' 'M1311' $base 8
    if ($LASTEXITCODE) { throw 'paired analysis failed' }
    Set-Status 'COMPLETE' 'Both arms audited and paired summary written.'
} catch {
    Set-Status 'STOPPED' $_.Exception.Message
    $_ | Out-String | Set-Content -LiteralPath (Join-Path $exp 'M1311_controller_error.txt') -Encoding utf8
    exit 1
}

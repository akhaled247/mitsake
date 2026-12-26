$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$statusPath = Join-Path $exp 'M1310_controller_status.json'

function Set-Status([string]$Stage, [string]$Detail) {
    $row = [pscustomobject]@{ experiment = 'M1310'; stage = $Stage; detail = $Detail; updated_utc = (Get-Date).ToUniversalTime().ToString('o') }
    $tmp = "$statusPath.tmp"
    $row | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $tmp -Encoding utf8
    Move-Item -LiteralPath $tmp -Destination $statusPath -Force
}

function Require-CompletedPanel([string]$Stem) {
    $panel = Join-Path $exp "${Stem}_panel.json"
    $stderr = Join-Path $exp "${Stem}_stderr.log"
    if (!(Test-Path -LiteralPath $panel)) { throw "$Stem exited without panel JSON" }
    if ((Get-Item -LiteralPath $stderr).Length -ne 0) { throw "$Stem wrote stderr; inspect arm log" }
}

try {
    Set-Status 'WAITING_FOR_CONTROL' 'Waiting for already-started control process 23572; no outcome inspection.'
    if (Get-Process -Id 23572 -ErrorAction SilentlyContinue) { Wait-Process -Id 23572 }
    Require-CompletedPanel 'M1310_panel_rollout'

    $stem = 'M1310_panel_static'
    $outNames = @("${stem}_panel.json", "${stem}_progress.jsonl", "${stem}_turns.jsonl", "${stem}_stdout.log", "${stem}_stderr.log")
    if (@($outNames | Where-Object { Test-Path -LiteralPath (Join-Path $exp $_) }).Count -gt 0) { throw 'static output collision' }
    $args = @(
        '-u', 'scripts/ex043_macondo_panel.py', '--base-seed', '20302936', '--games', '16',
        '--seat-swap-pairs', '--preserve-agent-racks',
        '--macondo-dir', 'C:\GitHub\scrabble\.tools\macondo-v1.0.8\unpacked',
        '--macondo-exe', 'C:\GitHub\scrabble\.tools\macondo-v1.0.8\unpacked\macondo-zig.exe',
        '--macondo-opponent', 'macondo-zig-auto', '--opponent-version', 'macondo-zig-v1.0.8+NWL23',
        '--siu-model', 'macondo-tf', '--siu-threads', '4', '--siu-movetime-ms', '2000',
        '--search-workers', '4', '--search-trials', '4', '--search-candidates', '6',
        '--search-rollout-depth', '1', '--search-total-decision-deadline-ms', '2000',
        '--search-decision-deadline-reserve-ms', '20', '--search-cooperative-movegen-deadline',
        '--search-warmup-native', '--include-search-public-views-in-turns',
        '--search-equity-lead-floor', '1000000', '--experiment-id', $stem,
        '--json-out', (Join-Path $exp "${stem}_panel.json"),
        '--progress-jsonl-out', (Join-Path $exp "${stem}_progress.jsonl"),
        '--turn-jsonl-out', (Join-Path $exp "${stem}_turns.jsonl")
    )
    Set-Status 'STATIC_ARM_RUNNING' 'Static action ablation started after control terminated; official outcomes remain unopened.'
    $p = Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $engine -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $exp "${stem}_stdout.log") `
        -RedirectStandardError (Join-Path $exp "${stem}_stderr.log") -PassThru
    [pscustomobject]@{ process_id = $p.Id; experiment = $stem; base_seed = 20302936; games = 16; started_utc = (Get-Date).ToUniversalTime().ToString('o') } `
        | ConvertTo-Json -Compress | Set-Content -LiteralPath (Join-Path $exp "${stem}_process.json") -Encoding utf8
    Wait-Process -Id $p.Id
    Require-CompletedPanel $stem

    Set-Status 'BLIND_AUDIT_RUNNING' 'Both arms complete; running outcome-excluding legal, configuration, pairing and clock audits.'
    & $python 'scripts/m1310_panel_tools.py' audit 'M1310_panel_rollout' 20302936 8 none
    if ($LASTEXITCODE -ne 0) { throw 'rollout-arm blind audit failed' }
    & $python 'scripts/m1310_panel_tools.py' audit 'M1310_panel_static' 20302936 8 1000000
    if ($LASTEXITCODE -ne 0) { throw 'static-arm blind audit failed' }

    Set-Status 'ANALYZING' 'Both outcome-excluding audits passed; paired analysis is now permitted.'
    & $python 'scripts/m1310_panel_tools.py' analyze 'M1310_panel_rollout' 'M1310_panel_static' 'M1310' 20302936 8
    if ($LASTEXITCODE -ne 0) { throw 'paired analysis failed' }
    Set-Status 'COMPLETE' 'Both arms audited and paired summary written.'
} catch {
    Set-Status 'FAILED' $_.Exception.Message
    exit 1
}

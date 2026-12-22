$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$tools = Join-Path $engine 'scripts\m1315_panel_tools.py'
$base = 20302992

function Run-Arm([string]$Stem, [bool]$Static) {
    $outs = @("${Stem}_panel.json", "${Stem}_progress.jsonl", "${Stem}_turns.jsonl", "${Stem}_stdout.log", "${Stem}_stderr.log")
    if (@($outs | Where-Object { Test-Path -LiteralPath (Join-Path $exp $_) }).Count) { throw "output collision for $Stem" }
    $args = @(
        '-u', 'scripts/ex043_macondo_panel.py', '--base-seed', "$base", '--games', '2',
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
    [pscustomobject]@{ experiment = $Stem; process_id = $p.Id; base_seed = $base; games = 2 } |
        ConvertTo-Json -Compress | Set-Content -LiteralPath (Join-Path $exp "${Stem}_process.json") -Encoding utf8
    Wait-Process -Id $p.Id
    if (!(Test-Path -LiteralPath (Join-Path $exp "${Stem}_panel.json"))) { throw "$Stem did not produce panel JSON" }
    if ((Get-Item -LiteralPath (Join-Path $exp "${Stem}_stderr.log")).Length) { throw "$Stem wrote stderr" }
}

try {
    Run-Arm 'M1315_smoke3_rollout' $false
    Run-Arm 'M1315_smoke3_static' $true
    & $python $tools audit 'M1315_smoke3_rollout' $base 1 none
    if ($LASTEXITCODE) { throw 'rollout blind audit failed' }
    & $python $tools audit 'M1315_smoke3_static' $base 1 1000000
    if ($LASTEXITCODE) { throw 'static blind audit failed' }
    & $python $tools smoke-summary 'M1315_smoke3_rollout' 'M1315_smoke3_static' $base
    if ($LASTEXITCODE) { throw 'smoke closeout failed' }
} catch {
    $_ | Out-String | Set-Content -LiteralPath (Join-Path $exp 'M1315_smoke_error.txt') -Encoding utf8
    exit 1
}





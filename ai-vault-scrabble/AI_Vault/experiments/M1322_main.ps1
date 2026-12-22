$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$analysisTool = Join-Path $engine 'scripts\m1322_panel_tools.py'
$base = 20302993
$clusters = 16

function Run-Arm([string]$Stem, [bool]$Candidate) {
    $suffixes = @('panel.json', 'progress.jsonl', 'turns.jsonl', 'stdout.log', 'stderr.log')
    foreach ($suffix in $suffixes) {
        $path = Join-Path $exp "${Stem}_$suffix"
        if (Test-Path -LiteralPath $path) { throw "output collision: $path" }
    }
    $args = @(
        '-u', 'scripts/ex043_macondo_panel.py', '--base-seed', "$base", '--games', '32',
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
    if ($Candidate) { $args += '--search-skip-sole-feasible-guarded-rollout' }
    $p = Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $engine -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $exp "${Stem}_stdout.log") `
        -RedirectStandardError (Join-Path $exp "${Stem}_stderr.log") -PassThru
    [pscustomobject]@{ experiment = $Stem; process_id = $p.Id; base_seed = $base; clusters = $clusters; candidate = $Candidate } |
        ConvertTo-Json -Compress | Set-Content -LiteralPath (Join-Path $exp "${Stem}_process.json") -Encoding utf8
    Wait-Process -Id $p.Id
    if (!(Test-Path -LiteralPath (Join-Path $exp "${Stem}_panel.json"))) { throw "$Stem produced no panel JSON" }
    if ((Get-Item -LiteralPath (Join-Path $exp "${Stem}_stderr.log")).Length) { throw "$Stem wrote stderr" }
}

try {
    Run-Arm 'M1322_main_control' $false
    Run-Arm 'M1322_main_skip' $true
    & $python $analysisTool audit 'M1322_main_control' false $base $clusters
    if ($LASTEXITCODE) { throw 'control blind audit failed' }
    & $python $analysisTool audit 'M1322_main_skip' true $base $clusters
    if ($LASTEXITCODE) { throw 'candidate blind audit failed' }
    & $python $analysisTool analyze 'M1322_main_control' 'M1322_main_skip' $base $clusters
    if ($LASTEXITCODE) { throw 'paired analysis failed' }
} catch {
    $_ | Out-String | Set-Content -LiteralPath (Join-Path $exp 'M1322_main_error.txt') -Encoding utf8
    exit 1
}

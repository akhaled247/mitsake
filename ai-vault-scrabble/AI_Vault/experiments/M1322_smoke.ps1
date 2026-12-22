$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$auditTool = Join-Path $engine 'scripts\m1315_panel_tools.py'
$base = 20303009

function Run-Arm([string]$Stem, [bool]$Candidate) {
    $suffixes = @('panel.json', 'progress.jsonl', 'turns.jsonl', 'stdout.log', 'stderr.log')
    foreach ($suffix in $suffixes) {
        $path = Join-Path $exp "${Stem}_$suffix"
        if (Test-Path -LiteralPath $path) { throw "output collision: $path" }
    }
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
    if ($Candidate) { $args += '--search-skip-sole-feasible-guarded-rollout' }
    $p = Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $engine -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $exp "${Stem}_stdout.log") `
        -RedirectStandardError (Join-Path $exp "${Stem}_stderr.log") -PassThru
    [pscustomobject]@{ experiment = $Stem; process_id = $p.Id; base_seed = $base; games = 2; candidate = $Candidate } |
        ConvertTo-Json -Compress | Set-Content -LiteralPath (Join-Path $exp "${Stem}_process.json") -Encoding utf8
    Wait-Process -Id $p.Id
    $reportPath = Join-Path $exp "${Stem}_panel.json"
    if (!(Test-Path -LiteralPath $reportPath)) { throw "$Stem did not produce panel JSON" }
    if ((Get-Item -LiteralPath (Join-Path $exp "${Stem}_stderr.log")).Length) { throw "$Stem wrote stderr" }
    $report = Get-Content -LiteralPath $reportPath -Raw | ConvertFrom-Json
    if ([bool]$report.search_skip_sole_feasible_guarded_rollout -ne $Candidate) { throw "$Stem candidate flag mismatch" }
    foreach ($expect in @{
        candidates = 6; trials = 4; search_rollout_depth = 1; search_candidate_pool = 'equity'
        search_total_decision_deadline_ms = 2000; search_decision_deadline_reserve_ms = 20
        search_workers = 4; siu_threads = 4; siu_movetime_ms = 2000
        opponent_version = 'macondo-zig-v1.0.8+NWL23'; search_reject_score_sacrifice_override = $true
    }.GetEnumerator()) {
        if ($report.($expect.Key) -ne $expect.Value) { throw "$Stem config mismatch: $($expect.Key)" }
    }
}

try {
    Run-Arm 'M1322_smoke_control' $false
    Run-Arm 'M1322_smoke_skip' $true
    & $python $auditTool audit 'M1322_smoke_control' $base 1 none
    if ($LASTEXITCODE) { throw 'control audit command failed' }
    & $python $auditTool audit 'M1322_smoke_skip' $base 1 none
    if ($LASTEXITCODE) { throw 'candidate audit command failed' }
    foreach ($stem in @('M1322_smoke_control', 'M1322_smoke_skip')) {
        $audit = Get-Content -LiteralPath (Join-Path $exp "${stem}_audit.json") -Raw | ConvertFrom-Json
        if ($audit.stage -ne 'integrity_pass') { throw "$stem blind audit failed" }
    }
    @{ stage = 'SMOKE_BLIND_AUDITS_PASS'; control = 'M1322_smoke_control'; candidate = 'M1322_smoke_skip'; base_seed = $base } |
        ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exp 'M1322_smoke_status.json') -Encoding utf8
} catch {
    $_ | Out-String | Set-Content -LiteralPath (Join-Path $exp 'M1322_smoke_error.txt') -Encoding utf8
    exit 1
}

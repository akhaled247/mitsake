$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$experiments = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$records = @()
foreach ($arm in @('control','candidate')) {
    $trials = if ($arm -eq 'control') { '4' } else { '64' }
    $id = "M1258_smoke_$arm"
    $argsList = @(
        'scripts\ex043_macondo_panel.py', '--base-seed', '12580801', '--games', '2',
        '--seat-swap-pairs', '--preserve-agent-racks', '--macondo-dir', $macondoDir,
        '--macondo-exe', (Join-Path $macondoDir 'macondo-zig.exe'),
        '--opponent-version', 'macondo-zig-v1.0.8+NWL23', '--siu-data-path', (Join-Path $macondoDir 'data'),
        '--siu-model', 'macondo-tf', '--siu-threads', '4', '--siu-onnx-threads', '1',
        '--siu-movetime-ms', '2000', '--search-workers', '4', '--search-candidates', '6',
        '--search-trials', $trials, '--search-rollout-depth', '1', '--search-candidate-pool', 'equity',
        '--search-reply-eval', 'max_score', '--search-rollout-utility', 'legacy',
        '--json-out', (Join-Path $experiments "${id}_panel.json"),
        '--progress-jsonl-out', (Join-Path $experiments "${id}_progress.jsonl"),
        '--turn-jsonl-out', (Join-Path $experiments "${id}_turns.jsonl"),
        '--experiment-id', $id, '--macondo-opponent', 'macondo-zig-auto',
        '--lexicon', (Join-Path $engine 'lexicons\nwl23.txt'), '--search-warmup-native',
        '--search-cooperative-movegen-deadline', '--search-total-decision-deadline-ms', '2000',
        '--search-decision-deadline-reserve-ms', '20'
    )
    Push-Location $engine
    try { & $python @argsList; $code = $LASTEXITCODE } finally { Pop-Location }
    if ($code -ne 0) { throw "$id runner failed with exit $code" }
    $panel = Get-Content (Join-Path $experiments "${id}_panel.json") -Raw | ConvertFrom-Json
    if ($panel.scheduled_games -ne 2 -or $panel.candidates -ne 6 -or $panel.trials -ne [int]$trials -or
        $panel.search_total_decision_deadline_ms -ne 2000 -or $panel.search_workers -ne 4 -or
        $panel.siu_model -ne 'macondo-tf' -or @($panel.games_detail).Count -ne 2 -or
        @($panel.games_detail | Where-Object truncated).Count -ne 0) { throw "$id summary preflight failed" }
    $records += [pscustomobject]@{experiment=$id; games=$panel.scheduled_games; candidates=$panel.candidates;
        trials=$panel.trials; search_workers=$panel.search_workers; siu_model=$panel.siu_model;
        outcome_fields_excluded_from_preflight_record=$true;
        panel_sha256=(Get-FileHash (Join-Path $experiments "${id}_panel.json") -Algorithm SHA256).Hash.ToLowerInvariant()}
}
$result = [pscustomobject]@{ experiment='M1258'; stage='seedless_preflight_pass'; official_seeds_invoked=$false;
    seed='12580801 development only'; arms=$records }
$result | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $experiments 'M1258_seedless_preflight.json') -Encoding utf8

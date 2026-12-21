$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$experiments = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$baseSeed = '20302747'
$seedRow = Select-String -Path (Join-Path $repo 'docs\plan\benchmark-seeds.md') -Pattern '^\| 20302747 \| 40 \| 20302786 \| INVOKED_RETIRED \|'
if (-not $seedRow) { throw 'M1258 fresh seed block is not INVOKED_RETIRED.' }

& $python (Join-Path $engine 'scripts\m1258_freeze.py') verify
if ($LASTEXITCODE -ne 0) { throw 'M1258 freeze verification failed before panel launch.' }
$sourceHash = (Get-FileHash (Join-Path $experiments 'M1258_source_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
$dependencyHash = (Get-FileHash (Join-Path $experiments 'M1258_dependency_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
@{ experiment='M1258'; stage='panel'; pid=$PID; seeds="$baseSeed-20302786 INVOKED_RETIRED"; source_freeze_sha256=$sourceHash; dependency_freeze_sha256=$dependencyHash; started_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $experiments 'M1258_launcher.process.json') -Encoding utf8

foreach ($arm in @('control','candidate')) {
    $trials = if ($arm -eq 'control') { '4' } else { '64' }
    $experiment = "M1258_$arm"
    $argsList = @(
        'scripts\ex043_macondo_panel.py', '--base-seed', $baseSeed, '--games', '80',
        '--seat-swap-pairs', '--preserve-agent-racks', '--macondo-dir', $macondoDir,
        '--macondo-exe', (Join-Path $macondoDir 'macondo-zig.exe'),
        '--opponent-version', 'macondo-zig-v1.0.8+NWL23', '--siu-data-path', (Join-Path $macondoDir 'data'),
        '--siu-model', 'macondo-tf', '--siu-threads', '4', '--siu-onnx-threads', '1',
        '--siu-movetime-ms', '2000', '--search-workers', '4',
        '--search-candidates', '6', '--search-trials', $trials, '--search-rollout-depth', '1',
        '--search-candidate-pool', 'equity', '--search-reply-eval', 'max_score',
        '--search-rollout-utility', 'legacy',
        '--json-out', (Join-Path $experiments "${experiment}_panel.json"),
        '--progress-jsonl-out', (Join-Path $experiments "${experiment}_progress.jsonl"),
        '--turn-jsonl-out', (Join-Path $experiments "${experiment}_turns.jsonl"),
        '--experiment-id', $experiment, '--macondo-opponent', 'macondo-zig-auto',
        '--lexicon', (Join-Path $engine 'lexicons\nwl23.txt'), '--search-warmup-native',
        '--search-cooperative-movegen-deadline', '--search-total-decision-deadline-ms', '2000',
        '--search-decision-deadline-reserve-ms', '20'
    )
    Push-Location $engine
    try {
        & $python @argsList 1> (Join-Path $experiments "${experiment}_stdout.log") 2> (Join-Path $experiments "${experiment}_stderr.log")
        $code = $LASTEXITCODE
    } catch {
        $_ | Out-String | Set-Content -LiteralPath (Join-Path $experiments "${experiment}_stderr.log") -Encoding utf8
        $code = 1
    } finally { Pop-Location }
    @{ experiment=$experiment; exit_code=$code; completed_utc=[DateTime]::UtcNow.ToString('o') } |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $experiments "${experiment}_exit.json") -Encoding utf8
    if ($code -ne 0) { exit $code }
}

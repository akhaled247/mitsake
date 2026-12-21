$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$experiments = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$outputs = @(
    'M1253_panel.json','M1253_progress.jsonl','M1253_turns.jsonl','M1253_panel_stdout.log',
    'M1253_panel_stderr.log','M1253_panel_exit.json','M1253_launcher.process.json',
    'M1253_view_generation_audit.json','M1253_summary.json','M1253_results.md'
)
foreach ($name in $outputs) {
    if (Test-Path -LiteralPath (Join-Path $experiments $name)) { throw "Output collision: $name" }
}
$seedRow = Select-String -Path (Join-Path $repo 'docs\plan\benchmark-seeds.md') -Pattern '^\| 20302707 \| 40 \| 20302746 \| INVOKED_RETIRED \|'
if (-not $seedRow) { throw 'M1253 block is not INVOKED_RETIRED.' }
& $python (Join-Path $engine 'scripts\m1253_freeze.py') verify
if ($LASTEXITCODE -ne 0) { throw 'M1253 source/dependency freeze verification failed.' }
$sourceHash = (Get-FileHash (Join-Path $experiments 'M1253_source_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
$dependencyHash = (Get-FileHash (Join-Path $experiments 'M1253_dependency_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
@{ experiment='M1253'; stage='panel'; pid=$PID; seeds='20302707-20302746 INVOKED_RETIRED'; source_freeze_sha256=$sourceHash; dependency_freeze_sha256=$dependencyHash; started_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $experiments 'M1253_launcher.process.json') -Encoding utf8
$argsList = @(
    'scripts\ex043_macondo_panel.py', '--base-seed', '20302707', '--games', '80',
    '--seat-swap-pairs', '--preserve-agent-racks', '--macondo-dir', $macondoDir,
    '--macondo-exe', (Join-Path $macondoDir 'macondo-zig.exe'),
    '--opponent-version', 'macondo-zig-v1.0.8+NWL23', '--siu-data-path', (Join-Path $macondoDir 'data'),
    '--siu-model', 'macondo-tf', '--siu-threads', '4', '--siu-onnx-threads', '1',
    '--siu-movetime-ms', '2000', '--search-workers', '4',
    '--json-out', (Join-Path $experiments 'M1253_panel.json'),
    '--progress-jsonl-out', (Join-Path $experiments 'M1253_progress.jsonl'),
    '--turn-jsonl-out', (Join-Path $experiments 'M1253_turns.jsonl'),
    '--experiment-id', 'M1253', '--macondo-opponent', 'macondo-zig-auto',
    '--lexicon', (Join-Path $engine 'lexicons\nwl23.txt'), '--search-warmup-native',
    '--search-cooperative-movegen-deadline', '--search-total-decision-deadline-ms', '2000',
    '--search-decision-deadline-reserve-ms', '20'
)
Push-Location $engine
try {
    & $python @argsList 1> (Join-Path $experiments 'M1253_panel_stdout.log') 2> (Join-Path $experiments 'M1253_panel_stderr.log')
    $code = $LASTEXITCODE
} catch {
    $_ | Out-String | Set-Content -LiteralPath (Join-Path $experiments 'M1253_panel_stderr.log') -Encoding utf8
    $code = 1
} finally {
    Pop-Location
}
@{ experiment='M1253'; exit_code=$code; completed_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $experiments 'M1253_panel_exit.json') -Encoding utf8
exit $code

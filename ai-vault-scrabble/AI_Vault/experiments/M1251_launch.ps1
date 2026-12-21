$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$experiments = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$processPath = Join-Path $experiments 'M1251_launcher.process.json'
$exitPath = Join-Path $experiments 'M1251_panel_exit.json'
$stdout = Join-Path $experiments 'M1251_panel_stdout.log'
$stderr = Join-Path $experiments 'M1251_panel_stderr.log'
$outputs = @(
    'M1251_panel.json','M1251_progress.jsonl','M1251_turns.jsonl','M1251_panel_stdout.log',
    'M1251_panel_stderr.log','M1251_panel_exit.json','M1251_launcher.process.json',
    'M1251_frozen_actions.json','M1251_fullgame_progress.jsonl','M1251_fullgame_results.json',
    'M1251_preholdout_gate.json','M1251_view_generation_audit.json','M1251_holdout_audit.json'
)
foreach ($name in $outputs) {
    if (Test-Path -LiteralPath (Join-Path $experiments $name)) { throw "Output collision: $name" }
}
$smoke = Get-Content (Join-Path $experiments 'M1251_smoke.json') | ConvertFrom-Json
if ($smoke.stage -ne 'seedless_smoke_pass') { throw 'M1251 seedless smoke did not pass.' }
$seedRow = Select-String -Path (Join-Path $repo 'docs\plan\benchmark-seeds.md') -Pattern '^\| 20302683 \| 24 \| 20302706 \| INVOKED_RETIRED \|'
if (-not $seedRow) { throw 'M1251 official seed block is not INVOKED_RETIRED.' }
& $python (Join-Path $engine 'scripts\m1251_freeze.py') verify
if ($LASTEXITCODE -ne 0) { throw 'M1251 source/dependency freeze verification failed.' }
$sourceHash = (Get-FileHash (Join-Path $experiments 'M1251_source_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
$dependencyHash = (Get-FileHash (Join-Path $experiments 'M1251_dependency_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
@{ experiment='M1251'; stage='view_generation'; pid=$PID; seeds='20302683-20302706 INVOKED_RETIRED'; source_freeze_sha256=$sourceHash; dependency_freeze_sha256=$dependencyHash; started_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath $processPath -Encoding utf8
$argsList = @(
    'scripts\ex043_macondo_panel.py', '--base-seed', '20302683', '--games', '48',
    '--seat-swap-pairs', '--preserve-agent-racks', '--macondo-dir', $macondoDir,
    '--macondo-exe', (Join-Path $macondoDir 'macondo-zig.exe'),
    '--opponent-version', 'macondo-zig-v1.0.8+NWL23', '--siu-data-path', (Join-Path $macondoDir 'data'),
    '--siu-threads', '1', '--siu-movetime-ms', '2000', '--search-workers', '1',
    '--json-out', (Join-Path $experiments 'M1251_panel.json'),
    '--progress-jsonl-out', (Join-Path $experiments 'M1251_progress.jsonl'),
    '--turn-jsonl-out', (Join-Path $experiments 'M1251_turns.jsonl'),
    '--include-search-public-views-in-turns', '--experiment-id', 'M1251',
    '--macondo-opponent', 'macondo-zig-auto', '--lexicon', (Join-Path $engine 'lexicons\nwl23.txt'),
    '--search-warmup-native', '--search-cooperative-movegen-deadline',
    '--search-total-decision-deadline-ms', '2000', '--search-decision-deadline-reserve-ms', '20'
)
Push-Location $engine
try {
    & $python @argsList 1> $stdout 2> $stderr
    $code = $LASTEXITCODE
} catch {
    $_ | Out-String | Set-Content -LiteralPath $stderr -Encoding utf8
    $code = 1
} finally {
    Pop-Location
}
@{ experiment='M1251'; exit_code=$code; completed_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath $exitPath -Encoding utf8
exit $code

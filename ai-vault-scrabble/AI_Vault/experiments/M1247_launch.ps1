$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$experiments = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$argsList = @(
    'scripts\ex043_macondo_panel.py', '--base-seed', '20302611', '--games', '48',
    '--seat-swap-pairs', '--preserve-agent-racks', '--macondo-dir', $macondoDir,
    '--macondo-exe', (Join-Path $macondoDir 'macondo-zig.exe'),
    '--opponent-version', 'macondo-zig-v1.0.8+NWL23', '--siu-data-path', (Join-Path $macondoDir 'data'),
    '--siu-threads', '1', '--siu-movetime-ms', '2000', '--search-workers', '1',
    '--json-out', (Join-Path $experiments 'M1247_panel.json'),
    '--progress-jsonl-out', (Join-Path $experiments 'M1247_progress.jsonl'),
    '--turn-jsonl-out', (Join-Path $experiments 'M1247_turns.jsonl'),
    '--include-search-public-views-in-turns', '--experiment-id', 'M1247',
    '--macondo-opponent', 'macondo-zig-auto', '--lexicon', (Join-Path $engine 'lexicons\nwl23.txt'),
    '--search-warmup-native', '--search-cooperative-movegen-deadline',
    '--search-total-decision-deadline-ms', '2000', '--search-decision-deadline-reserve-ms', '20'
)
$stdout = Join-Path $experiments 'M1247_panel_stdout.log'
$stderr = Join-Path $experiments 'M1247_panel_stderr.log'
$exitPath = Join-Path $experiments 'M1247_panel_exit.json'
Push-Location $engine
try {
    & $python @argsList 1> $stdout 2> $stderr
    $exitCode = $LASTEXITCODE
} catch {
    $_ | Out-String | Set-Content -LiteralPath $stderr -Encoding utf8
    $exitCode = 1
} finally {
    Pop-Location
}
@{ experiment='M1247'; pid=$PID; exit_code=$exitCode; completed_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath $exitPath -Encoding utf8
exit $exitCode

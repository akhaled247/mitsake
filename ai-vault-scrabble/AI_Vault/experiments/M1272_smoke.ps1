$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$baseSeed = 12720801
$reserved = Select-String -Path (Join-Path $repo 'docs\plan\benchmark-seeds.md') `
    -Pattern '^\| 20302827 \| 40 \| 20302866 \| RESERVED_NOT_INVOKED \|'
if (-not $reserved) { throw 'M1272 official block is not reserved.' }

foreach ($arm in @('raw', 'guarded')) {
    $id = "M1272_smoke2_$arm"
    foreach ($suffix in @('panel.json', 'progress.jsonl', 'turns.jsonl', 'audit.json')) {
        if (Test-Path -LiteralPath (Join-Path $exp "${id}_$suffix")) { throw "Smoke output already exists: ${id}_$suffix" }
    }
    $argsList = @(
        'scripts\ex043_macondo_panel.py', '--base-seed', "$baseSeed", '--games', '2',
        '--seat-swap-pairs', '--preserve-agent-racks', '--macondo-dir', $macondoDir,
        '--macondo-exe', (Join-Path $macondoDir 'macondo-zig.exe'),
        '--opponent-version', 'macondo-zig-v1.0.8+NWL23', '--siu-data-path', (Join-Path $macondoDir 'data'),
        '--siu-model', 'macondo-tf', '--siu-threads', '4', '--siu-onnx-threads', '1',
        '--siu-movetime-ms', '2000', '--search-workers', '4', '--search-candidates', '6',
        '--search-trials', '4', '--search-rollout-depth', '1', '--search-candidate-pool', 'equity',
        '--search-reply-eval', 'max_score', '--search-rollout-utility', 'legacy',
        '--json-out', (Join-Path $exp "${id}_panel.json"),
        '--progress-jsonl-out', (Join-Path $exp "${id}_progress.jsonl"),
        '--turn-jsonl-out', (Join-Path $exp "${id}_turns.jsonl"),
        '--experiment-id', $id, '--macondo-opponent', 'macondo-zig-auto',
        '--lexicon', (Join-Path $engine 'lexicons\nwl23.txt'), '--search-warmup-native',
        '--search-cooperative-movegen-deadline', '--search-total-decision-deadline-ms', '2000',
        '--search-decision-deadline-reserve-ms', '20'
    )
    if ($arm -eq 'raw') { $argsList += '--search-allow-score-sacrifice' }
    Push-Location $engine
    try {
        & $python @argsList 1> (Join-Path $exp "${id}_stdout.log") 2> (Join-Path $exp "${id}_stderr.log")
        $code = $LASTEXITCODE
    } finally { Pop-Location }
    @{ experiment=$id; exit_code=$code } | ConvertTo-Json |
        Set-Content -LiteralPath (Join-Path $exp "${id}_exit.json") -Encoding utf8
    if ($code -ne 0) { throw "$id smoke exited $code" }
    Push-Location $engine
    try { & $python 'scripts\m1272_audit_arm.py' smoke2 $arm --base-seed $baseSeed --clusters 1; $auditCode = $LASTEXITCODE }
    finally { Pop-Location }
    if ($auditCode -ne 0) { throw "$id outcome-excluding integrity audit failed" }
}
Write-Output 'M1272 seedless raw and guarded arm audits passed.'

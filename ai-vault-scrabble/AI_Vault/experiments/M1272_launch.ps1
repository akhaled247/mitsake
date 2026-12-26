$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$baseSeed = 20302827
$seedPath = Join-Path $repo 'docs\plan\benchmark-seeds.md'
$reserved = Select-String -Path $seedPath -Pattern '^\| 20302827 \| 40 \| 20302866 \| RESERVED_NOT_INVOKED \|'
if (-not $reserved) { throw 'M1272 seed block must be RESERVED_NOT_INVOKED before launch.' }
foreach ($arm in @('raw', 'guarded')) {
    foreach ($suffix in @('panel.json', 'progress.jsonl', 'turns.jsonl', 'stdout.log', 'stderr.log', 'exit.json', 'audit.json')) {
        if (Test-Path -LiteralPath (Join-Path $exp "M1272_panel_${arm}_$suffix")) { throw "Official output collision: M1272_panel_${arm}_$suffix" }
    }
    $smokeAudit = Get-Content (Join-Path $exp "M1272_smoke2_${arm}_audit.json") -Raw | ConvertFrom-Json
    if ($smokeAudit.stage -ne 'integrity_pass' -or $smokeAudit.outcome_fields_excluded -ne $true) {
        throw "M1272 $arm smoke integrity gate did not pass."
    }
}
& $python (Join-Path $engine 'scripts\m1272_freeze.py') create
if ($LASTEXITCODE -ne 0) { throw 'M1272 source/dependency freeze failed.' }
$freeze = Get-Content (Join-Path $exp 'M1272_source_freeze.json') -Raw | ConvertFrom-Json
if ($freeze.stage -ne 'frozen_before_official_invocation' -or $freeze.outputs_absent -ne $true) { throw 'M1272 freeze metadata invalid.' }
$old = '| 20302827 | 40 | 20302866 | RESERVED_NOT_INVOKED |'
$new = '| 20302827 | 40 | 20302866 | INVOKED_RETIRED |'
$text = [System.IO.File]::ReadAllText($seedPath)
$first = $text.IndexOf($old, [System.StringComparison]::Ordinal)
if ($first -lt 0 -or $text.IndexOf($old, $first + $old.Length, [System.StringComparison]::Ordinal) -ge 0) {
    throw 'M1272 seed lifecycle row is not unique.'
}
[System.IO.File]::WriteAllText($seedPath, $text.Replace($old, $new), [System.Text.UTF8Encoding]::new($false))
$sourceHash = (Get-FileHash (Join-Path $exp 'M1272_source_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
$dependencyHash = (Get-FileHash (Join-Path $exp 'M1272_dependency_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
@{ experiment='M1272'; stage='official_panel'; pid=$PID; seeds='20302827-20302866 INVOKED_RETIRED'; source_freeze_sha256=$sourceHash; dependency_freeze_sha256=$dependencyHash; started_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $exp 'M1272_launcher.process.json') -Encoding utf8

foreach ($arm in @('raw', 'guarded')) {
    $id = "M1272_panel_$arm"
    $argsList = @(
        'scripts\ex043_macondo_panel.py', '--base-seed', "$baseSeed", '--games', '80',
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
    } catch {
        $_ | Out-String | Set-Content -LiteralPath (Join-Path $exp "${id}_stderr.log") -Encoding utf8
        $code = 1
    } finally { Pop-Location }
    @{ experiment=$id; exit_code=$code; completed_utc=[DateTime]::UtcNow.ToString('o') } |
        ConvertTo-Json | Set-Content -LiteralPath (Join-Path $exp "${id}_exit.json") -Encoding utf8
    if ($code -ne 0) { throw "$id failed with exit $code; seed block remains INVOKED_RETIRED." }
    Write-Output "M1272 $arm arm completed; outcomes remain unopened."
}
& $python (Join-Path $engine 'scripts\m1272_analyze.py')
if ($LASTEXITCODE -ne 0) { throw 'M1272 audits or paired analysis failed; seed block remains INVOKED_RETIRED.' }

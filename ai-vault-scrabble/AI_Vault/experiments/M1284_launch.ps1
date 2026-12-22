param([switch]$PreflightOnly)
$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$macondoDir = Join-Path $repo '.tools\macondo-v1.0.8\unpacked'
$tools = Join-Path $engine 'scripts\m1284_panel_tools.py'
$officialBase = 20302867
$smokeBase = 12840802

function Invoke-Arm([string]$prefix, [string]$arm, [int]$baseSeed, [int]$games) {
    $id = "M1284_${prefix}_${arm}"
    foreach ($suffix in @('panel.json', 'progress.jsonl', 'turns.jsonl', 'stdout.log', 'stderr.log', 'exit.json', 'audit.json')) {
        $path = Join-Path $exp "${id}_${suffix}"
        if (Test-Path -LiteralPath $path) { throw "Output collision: $path" }
    }
    $argsList = @(
        'scripts\ex043_macondo_panel.py', '--base-seed', "$baseSeed", '--games', "$games",
        '--seat-swap-pairs', '--preserve-agent-racks', '--macondo-dir', $macondoDir,
        '--macondo-exe', (Join-Path $macondoDir 'macondo-zig.exe'),
        '--opponent-version', 'macondo-zig-v1.0.8+NWL23',
        '--siu-data-path', (Join-Path $macondoDir 'data'), '--siu-model', 'macondo-tf',
        '--siu-threads', '4', '--siu-onnx-threads', '1', '--siu-movetime-ms', '2000',
        '--search-workers', '4', '--search-candidates', '6', '--search-trials', '4',
        '--search-rollout-depth', '1', '--search-candidate-pool', 'equity',
        '--search-reply-eval', 'max_score', '--search-rollout-utility', 'legacy',
        '--json-out', (Join-Path $exp "${id}_panel.json"),
        '--progress-jsonl-out', (Join-Path $exp "${id}_progress.jsonl"),
        '--turn-jsonl-out', (Join-Path $exp "${id}_turns.jsonl"),
        '--experiment-id', $id, '--macondo-opponent', 'macondo-zig-auto',
        '--lexicon', (Join-Path $engine 'lexicons\nwl23.txt'), '--search-warmup-native',
        '--search-cooperative-movegen-deadline', '--search-total-decision-deadline-ms', '2000',
        '--search-decision-deadline-reserve-ms', '20'
    )
    if ($arm -eq 'paired') { $argsList += '--search-pair-trial-samples' }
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
    if ($code -ne 0) { throw "$id failed with exit $code; official seed block remains retired if invoked." }
    $clusters = if ($games -eq 2) { 1 } else { 40 }
    & $python $tools audit $prefix $arm $baseSeed $clusters
    if ($LASTEXITCODE -ne 0) { throw "$id independent integrity audit failed." }
}

if (-not (Test-Path -LiteralPath $python) -or -not (Test-Path -LiteralPath (Join-Path $macondoDir 'macondo-zig.exe'))) {
    throw 'Pinned Python or Macondo binary is missing.'
}

$smokePaths = @()
foreach ($arm in @('control', 'paired')) {
    foreach ($suffix in @('panel.json', 'progress.jsonl', 'turns.jsonl', 'stdout.log', 'stderr.log', 'exit.json', 'audit.json')) {
        $smokePaths += Join-Path $exp "M1284_smoke2_${arm}_${suffix}"
    }
}
$smokePresent = @($smokePaths | Where-Object { Test-Path -LiteralPath $_ }).Count
if ($smokePresent -eq 0) {
    Invoke-Arm 'smoke2' 'control' $smokeBase 2
    Invoke-Arm 'smoke2' 'paired' $smokeBase 2
} elseif ($smokePresent -eq $smokePaths.Count) {
    foreach ($arm in @('control', 'paired')) {
        $smokeAudit = Get-Content -LiteralPath (Join-Path $exp "M1284_smoke2_${arm}_audit.json") -Raw | ConvertFrom-Json
        if ($smokeAudit.stage -ne 'integrity_pass' -or $smokeAudit.outcome_fields_excluded -ne $true) {
            throw "M1284 $arm saved smoke integrity gate did not pass."
        }
    }
} else {
    throw 'M1284 has an incomplete smoke artifact set; preserve it and stop.'
}
if ($PreflightOnly) { Write-Output 'M1284 smoke preflight passed; no official seeds invoked.'; exit 0 }

$reserved = Select-String -Path (Join-Path $repo 'docs\plan\benchmark-seeds.md') `
    -Pattern '^\| 20302867 \| 40 \| 20302906 \| RESERVED_NOT_INVOKED \|'
if (-not $reserved) { throw 'M1284 fresh seed block is not uniquely reserved.' }
& $python $tools freeze
if ($LASTEXITCODE -ne 0) { throw 'M1284 source/dependency freeze failed.' }
$freeze = Get-Content -LiteralPath (Join-Path $exp 'M1284_source_freeze.json') -Raw | ConvertFrom-Json
if ($freeze.outputs_absent -ne $true) { throw 'M1284 freeze did not verify absent official outputs.' }

$seedPath = Join-Path $repo 'docs\plan\benchmark-seeds.md'
$old = '| 20302867 | 40 | 20302906 | RESERVED_NOT_INVOKED |'
$new = '| 20302867 | 40 | 20302906 | INVOKED_RETIRED |'
$text = [System.IO.File]::ReadAllText($seedPath)
if ($text.IndexOf($old, [System.StringComparison]::Ordinal) -lt 0 -or
    $text.IndexOf($old, $text.IndexOf($old, [System.StringComparison]::Ordinal) + $old.Length, [System.StringComparison]::Ordinal) -ge 0) {
    throw 'M1284 seed row is not unique.'
}
[System.IO.File]::WriteAllText($seedPath, $text.Replace($old, $new), [System.Text.UTF8Encoding]::new($false))
$sourceHash = (Get-FileHash (Join-Path $exp 'M1284_source_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
$dependencyHash = (Get-FileHash (Join-Path $exp 'M1284_dependency_freeze.json') -Algorithm SHA256).Hash.ToLowerInvariant()
@{ experiment='M1284'; stage='official_panel'; pid=$PID; seeds='20302867-20302906 INVOKED_RETIRED'; source_freeze_sha256=$sourceHash; dependency_freeze_sha256=$dependencyHash; started_utc=[DateTime]::UtcNow.ToString('o') } |
    ConvertTo-Json | Set-Content -LiteralPath (Join-Path $exp 'M1284_launcher.process.json') -Encoding utf8

Invoke-Arm 'panel' 'control' $officialBase 80
Invoke-Arm 'panel' 'paired' $officialBase 80
& $python $tools analyze
if ($LASTEXITCODE -ne 0) { throw 'M1284 audited paired analysis failed; seed block remains INVOKED_RETIRED.' }

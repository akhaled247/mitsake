$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$exp = $PSScriptRoot
$runnerPids = @(31752, 23960)
$statusPath = Join-Path $exp 'M1372_live_status.json'
$auditLog = Join-Path $exp 'M1372_finalize_audit.log'
$analysisLog = Join-Path $exp 'M1372_finalize_analysis.log'
$py = Join-Path $repo 'mitsake\.venv\Scripts\python.exe'
$tools = Join-Path $exp 'M1371_tools.py'

function Save-Status([string]$Stage, [string]$Detail = '') {
    $status = Get-Content -LiteralPath $statusPath -Raw | ConvertFrom-Json
    $status.stage = $Stage
    $status | Add-Member -NotePropertyName last_updated -NotePropertyValue (Get-Date).ToString('o') -Force
    if ($Detail) { $status | Add-Member -NotePropertyName detail -NotePropertyValue $Detail -Force }
    $status | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $statusPath -Encoding utf8
}

while ($true) {
    $live = @(Get-CimInstance Win32_Process | Where-Object {
        ($runnerPids -contains [int]$_.ProcessId) -and
        ($_.CommandLine -match 'ex043_macondo_panel\.py') -and
        ($_.CommandLine -match '--experiment-id M1372_main')
    })
    if ($live.Count -eq 0) { break }
    Save-Status 'RUNNING' ("verified M1372 runner PIDs active: " + (($live | ForEach-Object ProcessId) -join ','))
    Start-Sleep -Seconds 60
}
Start-Sleep -Seconds 2

$panel = Join-Path $exp 'M1372_main.panel.json'
$progress = Join-Path $exp 'M1372_main.progress.jsonl'
$turns = Join-Path $exp 'M1372_main.turns.jsonl'
if (-not ((Test-Path $panel) -and (Test-Path $progress) -and (Test-Path $turns))) {
    Save-Status 'INTEGRITY_STOP_INCOMPLETE_OUTPUT' 'Runner exited without all three main output files; outcomes remain unopened.'
    exit 2
}

$freeze = Get-Content (Join-Path $exp 'M1372_source_freeze.json') -Raw | ConvertFrom-Json
foreach ($entry in $freeze.sha256.PSObject.Properties) {
    $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $entry.Name).Hash.ToLower()
    if ($actual -ne $entry.Value) {
        Save-Status 'INTEGRITY_STOP_FREEZE_MISMATCH' ("frozen input changed: " + $entry.Name)
        exit 2
    }
}

Save-Status 'BLIND_AUDITING' 'Outcome fields excluded.'
& $py $tools audit-main --experiment M1372 --smoke-seed 20303148 --base-seed 20303149 --clusters 231 --bootstrap-seed 13720001 *> $auditLog
if ($LASTEXITCODE -ne 0) {
    Save-Status 'INTEGRITY_STOP_AUDIT_FAILED' 'Outcome analysis not run; seed block stays INVOKED_RETIRED.'
    exit 2
}

Save-Status 'ANALYZING_AFTER_BLIND_AUDIT' 'Blind audit passed; running the preregistered analysis.'
& $py $tools analyze-main --experiment M1372 --smoke-seed 20303148 --base-seed 20303149 --clusters 231 --bootstrap-seed 13720001 *> $analysisLog
if ($LASTEXITCODE -ne 0 -or -not (Test-Path (Join-Path $exp 'M1372_summary.json'))) {
    Save-Status 'ANALYSIS_INCOMPLETE' 'Audit passed but summary did not complete; seed block stays INVOKED_RETIRED.'
    exit 2
}

$summary = Get-Content (Join-Path $exp 'M1372_summary.json') -Raw | ConvertFrom-Json
$spreadCI = '[{0:N3}, {1:N3}]' -f $summary.seed_cluster_bootstrap_ci95[0], $summary.seed_cluster_bootstrap_ci95[1]
$mpCI = '[{0:N4}, {1:N4}]' -f $summary.cluster_match_points_bootstrap_ci95[0], $summary.cluster_match_points_bootstrap_ci95[1]
$gate = if ($summary.clear_registered_bar) { 'PASSED' } else { 'FAILED' }
$report = @"
# M1372 results — independent Macondo v1.0.8 go auto confirmation

Blind audit passed on $($summary.games) games. Match-point estimate: $('{0:N4}' -f $summary.mean_cluster_match_points), 95% paired-cluster bootstrap CI $mpCI. W-D-L: $($summary.wins)-$($summary.draws)-$($summary.losses). Mean spread: $('{0:N3}' -f $summary.mean_game_spread), 95% cluster CI $spreadCI. Registered gate: $gate.

Opponent is pinned Macondo Zig v1.0.8 SIU go auto; this is not labelled as the automatic API SIMMING_BOT rung. See M1372_summary.json, M1372_main_audit.json and the raw main files for clock and replay evidence.
"@
Set-Content -LiteralPath (Join-Path $exp 'M1372_results.md') -Value $report -Encoding utf8

$seedFile = Join-Path $repo 'docs\plan\benchmark-seeds.md'
$seedText = [IO.File]::ReadAllText($seedFile)
$oldRow = '| 20303149 | 231 | 20303379 | INVOKED_RETIRED |'
$newRow = '| 20303149 | 231 | 20303379 | CONSUMED |'
if (-not $seedText.Contains($oldRow)) {
    Save-Status 'SUMMARY_COMPLETE_SEED_STATUS_REVIEW' 'Summary exists; seed row did not match expected invoked-retired state.'
    exit 2
}
$seedText = $seedText.Replace($oldRow, $newRow)
[IO.File]::WriteAllText($seedFile, $seedText, [Text.Encoding]::UTF8)

$line = 'M1372 CLOSED / ' + $gate + ': ' + $summary.wins + '-' + $summary.draws + '-' + $summary.losses + ' vs pinned Macondo v1.0.8 SIU go auto; mean cluster match points ' + ('{0:N4}' -f $summary.mean_cluster_match_points) + ' with 95% CI ' + $mpCI + '; mean spread ' + ('{0:N3}' -f $summary.mean_game_spread) + ' with CI ' + $spreadCI + '. Audit passed. See experiments/M1372_results.md.'
foreach ($path in @((Join-Path $repo 'ai-vault-scrabble\AI_Vault\AGENT_CURRENT.md'), (Join-Path $repo 'RESEARCH_LOG.md'))) {
    [IO.File]::AppendAllText($path, "`r`n`r`n$line`r`n", [Text.Encoding]::UTF8)
}
Save-Status 'COMPLETE' 'Blind audit, preregistered analysis, summary, and seed consumption completed.'

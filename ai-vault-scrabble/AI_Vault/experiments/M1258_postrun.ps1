param([Parameter(Mandatory=$true)][int]$LauncherPid)
$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$status = 'C:\Temp\M1258_postrun_status.json'
Wait-Process -Id $LauncherPid -ErrorAction SilentlyContinue
foreach ($arm in @('control','candidate')) {
    $path = Join-Path $exp "M1258_${arm}_exit.json"
    if (-not (Test-Path -LiteralPath $path)) {
        @{stage='panel_failed';error="missing $arm exit record";utc=[DateTime]::UtcNow.ToString('o')} |
            ConvertTo-Json | Set-Content -LiteralPath $status
        exit 2
    }
    $record = Get-Content $path -Raw | ConvertFrom-Json
    if ($record.exit_code -ne 0) {
        @{stage='panel_failed';arm=$arm;exit_code=$record.exit_code;utc=[DateTime]::UtcNow.ToString('o')} |
            ConvertTo-Json | Set-Content -LiteralPath $status
        exit 3
    }
}
Push-Location $engine
try {
    & '.venv\Scripts\python.exe' 'scripts\m1258_analyze.py' *> 'C:\Temp\M1258_analysis.log'
    $code = $LASTEXITCODE
} finally { Pop-Location }
if ($code -ne 0) {
    @{stage='analysis_or_audit_failed';exit_code=$code;utc=[DateTime]::UtcNow.ToString('o')} |
        ConvertTo-Json | Set-Content -LiteralPath $status
    exit $code
}
$summary = Get-Content (Join-Path $exp 'M1258_summary.json') -Raw | ConvertFrom-Json
if ($summary.stage -ne 'analyzed_after_both_integrity_passes' -or $summary.games_per_arm -ne 80 -or $summary.seed_clusters -ne 40) {
    @{stage='summary_validation_failed';utc=[DateTime]::UtcNow.ToString('o')} |
        ConvertTo-Json | Set-Content -LiteralPath $status
    exit 4
}
$sha = (Get-FileHash (Join-Path $exp 'M1258_summary.json') -Algorithm SHA256).Hash.ToLowerInvariant()
@{stage='complete';summary_sha256=$sha;seed_status='CONSUMED';utc=[DateTime]::UtcNow.ToString('o')} |
    ConvertTo-Json | Set-Content -LiteralPath $status

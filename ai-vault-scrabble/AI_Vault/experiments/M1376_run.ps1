$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$exp = $PSScriptRoot
$py = Join-Path $repo 'mitsake\.venv\Scripts\python.exe'
$screen = Join-Path $repo 'mitsake\scripts\m1376_round_checkpoint_screen.py'
$freezePath = Join-Path $exp 'M1376_source_freeze.json'
$statusPath = Join-Path $exp 'M1376_live_status.json'
function Save-Status([string]$Stage,[string]$Detail) {
  [ordered]@{experiment='M1376';stage=$Stage;detail=$Detail;updated=(Get-Date).ToString('o')} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $statusPath -Encoding utf8
}
function Verify-Freeze {
  $freeze=Get-Content -LiteralPath $freezePath -Raw | ConvertFrom-Json
  foreach($entry in $freeze.source_sha256.PSObject.Properties) {
    if(-not (Test-Path -LiteralPath $entry.Name)){throw "frozen input missing: $($entry.Name)"}
    $actual=(Get-FileHash -Algorithm SHA256 -LiteralPath $entry.Name).Hash.ToLower()
    if($actual -ne $entry.Value){throw "frozen input changed: $($entry.Name)"}
  }
}
function Run-Step([string]$Stage,[int]$Seed,[int]$Games,[string]$Out,[string]$Log) {
  Verify-Freeze
  Save-Status $Stage ('running '+$Log)
  & $py $screen --seed-start $Seed --games $Games --output (Join-Path $exp $Out) *> (Join-Path $exp $Log)
  if($LASTEXITCODE -ne 0){throw "$Stage failed with exit code $LASTEXITCODE; see $Log"}
}
try {
  Verify-Freeze
  Run-Step 'ACTIVATION_SMOKE' 137619998 1 'M1376_smoke.json' 'M1376_smoke.log'
  Run-Step 'OUTCOME_BLIND_DIAGNOSTIC' 137610000 16 'M1376_pilot.json' 'M1376_pilot.log'
  Save-Status 'COMPLETE' 'Outcome-blind fixed-cap checkpoint activation screen completed; no outcomes opened.'
} catch { Save-Status 'FAILED' $_.Exception.Message; exit 1 }


$ErrorActionPreference='Stop'
$repo=(Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$exp=$PSScriptRoot
$py=Join-Path $repo 'mitsake\.venv\Scripts\python.exe'
$screen=Join-Path $repo 'mitsake\scripts\m1377_uniform_checkpoint_terminal.py'
$freezePath=Join-Path $exp 'M1377_source_freeze.json'
$statusPath=Join-Path $exp 'M1377_live_status.json'
function Save-Status([string]$Stage,[string]$Detail){[ordered]@{experiment='M1377';stage=$Stage;detail=$Detail;updated=(Get-Date).ToString('o')}|ConvertTo-Json -Depth 4|Set-Content -LiteralPath $statusPath -Encoding utf8}
function Verify-Freeze{$f=Get-Content -LiteralPath $freezePath -Raw|ConvertFrom-Json;foreach($e in $f.source_sha256.PSObject.Properties){if(-not(Test-Path -LiteralPath $e.Name)){throw "missing frozen input $($e.Name)"};$a=(Get-FileHash -Algorithm SHA256 -LiteralPath $e.Name).Hash.ToLower();if($a-ne$e.Value){throw "hash mismatch $($e.Name)"}}}
function Run-Step([string]$Stage,[int]$Seed,[int]$Games,[string]$Out,[string]$Log){Verify-Freeze;Save-Status $Stage ('running '+$Log);& $py $screen --seed-start $Seed --games $Games --output (Join-Path $exp $Out) *> (Join-Path $exp $Log);if($LASTEXITCODE-ne 0){throw "$Stage failed exit $LASTEXITCODE; see $Log"}}
try{Verify-Freeze;Run-Step 'ACTIVATION_SMOKE' 137719999 1 'M1377_smoke.json' 'M1377_smoke.log';Run-Step 'PAIRED_TERMINAL_CONFIRMATION' 137710000 96 'M1377_results.json' 'M1377_main.log';Save-Status 'COMPLETE' 'Registered paired terminal continuation completed.'}catch{Save-Status 'FAILED' $_.Exception.Message;exit 1}

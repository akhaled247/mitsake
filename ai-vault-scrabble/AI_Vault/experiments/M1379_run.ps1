$ErrorActionPreference = 'Stop'
$exp = $PSScriptRoot
$repo = (Resolve-Path (Join-Path $exp '..\..\..')).Path
$python = Join-Path $repo 'mitsake\.venv\Scripts\python.exe'
$runner = Join-Path $repo 'mitsake\scripts\m1379_spatial_transfer_confirmation.py'
$output = Join-Path $exp 'M1379_results.json'
$stdout = Join-Path $exp 'M1379_main.stdout.log'
$stderr = Join-Path $exp 'M1379_main.stderr.log'
if (Test-Path -LiteralPath $output) { throw 'M1379 result already exists' }
$process = Start-Process -FilePath $python -ArgumentList @(
    $runner, '--mode', 'confirm', '--seed-start', '137920000', '--games', '1344', '--output', $output
) -WorkingDirectory (Join-Path $repo 'mitsake') -WindowStyle Hidden -PassThru `
  -RedirectStandardOutput $stdout -RedirectStandardError $stderr
[ordered]@{experiment='M1379';pid=$process.Id;seed_start=137920000;games=1344;started=$process.StartTime.ToString('o');stdout=$stdout;stderr=$stderr} |
    ConvertTo-Json -Depth 4 | Set-Content -LiteralPath (Join-Path $exp 'M1379_process.json') -Encoding utf8
"PID=$($process.Id)"

$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $repo 'mitsake\.venv\Scripts\python.exe'
$runner = Join-Path $repo '.tools\quackle-35e11bb\m1126_runner.py'
$analysis = Join-Path $exp 'M1126_paired_analysis.py'
$statusPath = Join-Path $exp 'M1126_process_status.json'
function Save-Status($stage, $fields = @{}) {
  $obj = [ordered]@{ experiment='M1126'; stage=$stage; updated_utc=[DateTime]::UtcNow.ToString('o') }
  foreach ($key in $fields.Keys) { $obj[$key] = $fields[$key] }
  [IO.File]::WriteAllText($statusPath, ($obj | ConvertTo-Json -Depth 5))
}
Save-Status 'CONTROL_RUNNING'
$env:M1126_ROLLOUT_DEPTH = '1'
& $python $runner --panel 20302171 40 M1126_control 1> (Join-Path $exp 'M1126_control_launcher.stdout.log') 2> (Join-Path $exp 'M1126_control_launcher.stderr.log')
$controlExit = $LASTEXITCODE
Save-Status 'CONTROL_FINISHED' @{ control_exit=$controlExit }
if ($controlExit -ne 0) { exit $controlExit }
Save-Status 'CANDIDATE_RUNNING' @{ control_exit=$controlExit }
$env:M1126_ROLLOUT_DEPTH = '2'
& $python $runner --panel 20302171 40 M1126_depth2 1> (Join-Path $exp 'M1126_depth2_launcher.stdout.log') 2> (Join-Path $exp 'M1126_depth2_launcher.stderr.log')
$candidateExit = $LASTEXITCODE
Save-Status 'CANDIDATE_FINISHED' @{ control_exit=$controlExit; candidate_exit=$candidateExit }
if ($candidateExit -ne 0) { exit $candidateExit }
Save-Status 'PAIRED_ANALYSIS_RUNNING' @{ control_exit=$controlExit; candidate_exit=$candidateExit }
& $python $analysis M1126_control M1126_depth2 1> (Join-Path $exp 'M1126_analysis.stdout.log') 2> (Join-Path $exp 'M1126_analysis.stderr.log')
$analysisExit = $LASTEXITCODE
Save-Status 'COMPLETE' @{ control_exit=$controlExit; candidate_exit=$candidateExit; analysis_exit=$analysisExit }
exit $analysisExit

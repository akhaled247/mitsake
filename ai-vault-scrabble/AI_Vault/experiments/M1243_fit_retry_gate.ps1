$ErrorActionPreference = 'Stop'
$root = 'C:\GitHub\scrabble'
$exp = Join-Path $root 'ai-vault-scrabble\AI_Vault\experiments'
$fitPid = 20572
$fitResultPath = Join-Path $exp 'M1243_fit_result.json'
$modelDir = Join-Path $exp 'M1243_models'
$heldoutPath = Join-Path $exp 'M1243_heldout.jsonl'
$heldoutAuditPath = Join-Path $exp 'M1243_heldout_audit.json'
$trainerPath = Join-Path $root 'training\m1243_spatial_value.py'
$freezePath = Join-Path $exp 'M1243_source_freeze.json'
$preflightPath = Join-Path $exp 'M1243_fit_retry_eval_preflight.json'
$resultPath = Join-Path $exp 'M1243_heldout_evaluation.json'
$failurePath = Join-Path $exp 'M1243_fit_retry_gate_failure.json'
$python = Join-Path $root 'mitsake\.venv\Scripts\python.exe'

try {
    while ($null -ne (Get-Process -Id $fitPid -ErrorAction SilentlyContinue)) {
        Start-Sleep -Seconds 20
    }

    if (Test-Path -LiteralPath $failurePath) { throw 'retry gate failure record already exists' }
    if (Test-Path -LiteralPath $resultPath) { throw 'held-out evaluation already exists' }
    if (-not (Test-Path -LiteralPath $fitResultPath)) { throw 'fit result missing after fit process exit' }
    if ((Get-Item -LiteralPath (Join-Path $exp 'M1243_fit_retry.stderr.log')).Length -ne 0) { throw 'fit stderr is not empty' }

    $freeze = Get-Content -LiteralPath $freezePath -Raw | ConvertFrom-Json
    $fit = Get-Content -LiteralPath $fitResultPath -Raw | ConvertFrom-Json
    $heldoutAudit = Get-Content -LiteralPath $heldoutAuditPath -Raw | ConvertFrom-Json
    $trainerHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $trainerPath).Hash.ToLower()
    $heldoutHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $heldoutPath).Hash.ToLower()
    if ($trainerHash -ne $freeze.trainer_sha256) { throw 'trainer hash differs from frozen source' }
    if ($fit.stage -ne 'models_frozen_validation_descriptive') { throw 'fit result stage is invalid' }
    if ($heldoutHash -ne $heldoutAudit.sha256) { throw 'held-out hash differs from integrity audit' }
    foreach ($name in @('control.pt', 'candidate.pt')) {
        if (-not (Test-Path -LiteralPath (Join-Path $modelDir $name))) { throw "missing model: $name" }
    }
    if ($fit.control_sha256 -ne (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $modelDir 'control.pt')).Hash.ToLower()) { throw 'control model hash mismatch' }
    if ($fit.candidate_sha256 -ne (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $modelDir 'candidate.pt')).Hash.ToLower()) { throw 'candidate model hash mismatch' }
    if ($heldoutAudit.models_evaluated -ne $false -or $heldoutAudit.games -ne 400 -or -not $heldoutAudit.seed_block_exact) { throw 'held-out integrity audit is invalid' }

    [ordered]@{
        experiment = 'M1243'
        stage = 'heldout_evaluation_preflight_pass'
        prepared = (Get-Date).ToString('o')
        trainer_sha256 = $trainerHash
        control_model_sha256 = $fit.control_sha256
        candidate_model_sha256 = $fit.candidate_sha256
        heldout_sha256 = $heldoutHash
        heldout_games = $heldoutAudit.games
        heldout_positions = $heldoutAudit.positions
        cpu = 'CPU'
        fit_result_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $fitResultPath).Hash.ToLower()
    } | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $preflightPath -Encoding utf8

    $started = (Get-Date).ToString('o')
    & $python (Join-Path $root 'training\m1243_spatial_value.py') evaluate `
        --heldout $heldoutPath --model-dir $modelDir --fit-result $fitResultPath `
        --output $resultPath 1> (Join-Path $exp 'M1243_heldout_eval_retry.stdout.log') `
        2> (Join-Path $exp 'M1243_heldout_eval_retry.stderr.log')
    $exitCode = $LASTEXITCODE
    [ordered]@{
        experiment = 'M1243'
        stage = if ($exitCode -eq 0) { 'heldout_evaluation_complete' } else { 'heldout_evaluation_failed' }
        started = $started
        completed = (Get-Date).ToString('o')
        exit_code = $exitCode
        result = $resultPath
    } | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $exp 'M1243_heldout_eval_retry.process.json') -Encoding utf8
    if ($exitCode -ne 0) { throw "held-out evaluator exited $exitCode" }
}
catch {
    [ordered]@{
        experiment = 'M1243'
        stage = 'fit_retry_gate_failed'
        failed = (Get-Date).ToString('o')
        error = $_.Exception.Message
    } | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $failurePath -Encoding utf8
}

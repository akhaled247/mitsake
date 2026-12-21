$ErrorActionPreference = 'Stop'
$root = 'C:\GitHub\scrabble'
$exp = Join-Path $root 'ai-vault-scrabble\AI_Vault\experiments'
$fitPids = @(35016, 32008)
$fitResultPath = Join-Path $exp 'M1243_fit_result.json'
$fitErrPath = Join-Path $exp 'M1243_fit.stderr.log'
$modelDir = Join-Path $exp 'M1243_models'
$heldoutPath = Join-Path $exp 'M1243_heldout.jsonl'
$heldoutAuditPath = Join-Path $exp 'M1243_heldout_audit.json'
$trainerPath = Join-Path $root 'training\m1243_spatial_value.py'
$freezePath = Join-Path $exp 'M1243_source_freeze.json'
$preflightPath = Join-Path $exp 'M1243_heldout_eval_preflight.json'
$resultPath = Join-Path $exp 'M1243_heldout_evaluation.json'
$failurePath = Join-Path $exp 'M1243_heldout_eval_failure.json'
$python = Join-Path $root 'mitsake\.venv\Scripts\python.exe'

try {
    while (@(Get-Process -Id $fitPids -ErrorAction SilentlyContinue).Count -gt 0) {
        Start-Sleep -Seconds 15
    }

    if (Test-Path -LiteralPath $failurePath) { throw 'evaluation failure record already exists' }
    if (Test-Path -LiteralPath $resultPath) { throw 'held-out evaluation output already exists' }
    if (-not (Test-Path -LiteralPath $fitResultPath)) { throw 'fit result is missing after fit process exit' }
    if ((Get-Item -LiteralPath $fitErrPath).Length -ne 0) { throw 'fit stderr is not empty' }

    $freeze = Get-Content -LiteralPath $freezePath -Raw | ConvertFrom-Json
    $fit = Get-Content -LiteralPath $fitResultPath -Raw | ConvertFrom-Json
    $heldoutAudit = Get-Content -LiteralPath $heldoutAuditPath -Raw | ConvertFrom-Json
    $trainerHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $trainerPath).Hash.ToLower()
    $heldoutHash = (Get-FileHash -Algorithm SHA256 -LiteralPath $heldoutPath).Hash.ToLower()
    if ($trainerHash -ne $freeze.trainer_sha256) { throw 'trainer hash differs from preregistered source freeze' }
    if ($trainerHash -ne $freeze.trainer_sha256) { throw 'evaluation script hash differs from preregistered source freeze' }
    if ($fit.stage -ne 'models_frozen_validation_descriptive') { throw 'fit result stage is not frozen' }
    if ($heldoutHash -ne $heldoutAudit.sha256) { throw 'held-out data hash differs from integrity audit' }
    foreach ($name in @('control.pt', 'candidate.pt')) {
        if (-not (Test-Path -LiteralPath (Join-Path $modelDir $name))) { throw "missing model file: $name" }
    }
    if ($fit.control_sha256 -ne (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $modelDir 'control.pt')).Hash.ToLower()) { throw 'control model hash mismatch' }
    if ($fit.candidate_sha256 -ne (Get-FileHash -Algorithm SHA256 -LiteralPath (Join-Path $modelDir 'candidate.pt')).Hash.ToLower()) { throw 'candidate model hash mismatch' }
    if ($heldoutAudit.models_evaluated -ne $false -or $heldoutAudit.games -ne 400 -or -not $heldoutAudit.seed_block_exact) { throw 'held-out integrity audit is invalid' }

    $preflight = [ordered]@{
        experiment = 'M1243'
        stage = 'heldout_evaluation_preflight_pass'
        prepared = (Get-Date).ToString('o')
        trainer_sha256 = $trainerHash
        evaluation_script_sha256 = $trainerHash
        control_model_sha256 = $fit.control_sha256
        candidate_model_sha256 = $fit.candidate_sha256
        heldout_sha256 = $heldoutHash
        heldout_games = $heldoutAudit.games
        heldout_positions = $heldoutAudit.positions
        evaluation_cpu = 'CPU'
        logical_processors = [Environment]::ProcessorCount
        evaluator_torch_threads = 'PyTorch runtime default; training used 4 CPU threads'
        fit_result_sha256 = (Get-FileHash -Algorithm SHA256 -LiteralPath $fitResultPath).Hash.ToLower()
    }
    $preflight | ConvertTo-Json -Depth 8 | Set-Content -LiteralPath $preflightPath -Encoding utf8

    $started = (Get-Date).ToString('o')
    & $python (Join-Path $root 'training\m1243_spatial_value.py') evaluate `
        --heldout $heldoutPath --model-dir $modelDir --fit-result $fitResultPath `
        --output $resultPath 1> (Join-Path $exp 'M1243_heldout_eval.stdout.log') `
        2> (Join-Path $exp 'M1243_heldout_eval.stderr.log')
    $exitCode = $LASTEXITCODE
    $record = [ordered]@{
        experiment = 'M1243'
        stage = if ($exitCode -eq 0) { 'heldout_evaluation_complete' } else { 'heldout_evaluation_failed' }
        started = $started
        completed = (Get-Date).ToString('o')
        exit_code = $exitCode
        result = $resultPath
    }
    $record | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $exp 'M1243_heldout_eval.process.json') -Encoding utf8
    if ($exitCode -ne 0) { throw "held-out evaluator exited $exitCode" }
}
catch {
    [ordered]@{
        experiment = 'M1243'
        stage = 'heldout_evaluation_gate_failed'
        failed = (Get-Date).ToString('o')
        error = $_.Exception.Message
    } | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath $failurePath -Encoding utf8
}

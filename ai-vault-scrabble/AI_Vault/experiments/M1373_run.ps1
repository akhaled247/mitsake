$ErrorActionPreference = 'Stop'
$repo = (Resolve-Path (Join-Path $PSScriptRoot '..\..\..')).Path
$exp = $PSScriptRoot
$py = Join-Path $repo 'mitsake\.venv\Scripts\python.exe'
$freezePath = Join-Path $exp 'M1373_source_freeze.json'
$statusPath = Join-Path $exp 'M1373_live_status.json'
$scriptPath = Join-Path $repo 'mitsake\scripts\m1243_generate_spatial_selfplay.py'
$validator = Join-Path $repo 'training\m1373_validate_smoke.py'
$trainer = Join-Path $repo 'training\m1373_spatial_outcome.py'
$evaluator = Join-Path $repo 'training\m1373_evaluate.py'

function Save-Status([string]$Stage, [string]$Detail) {
    $status = [ordered]@{experiment='M1373';stage=$Stage;detail=$Detail;updated=(Get-Date).ToString('o')}
    $status | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $statusPath -Encoding utf8
}

function Run-Step([string]$Stage, [string[]]$Arguments, [string]$LogName) {
    Save-Status $Stage ('running ' + $LogName)
    $log = Join-Path $exp $LogName
    & $py @Arguments *> $log
    if ($LASTEXITCODE -ne 0) { throw "$Stage failed with exit code $LASTEXITCODE; see $LogName" }
}

try {
    Save-Status 'WAITING_FOR_M1372' 'No M1373 self-play or training while M1372 runners/finalizer remain active.'
    while ($true) {
        $m1372Runner = @(Get-CimInstance Win32_Process | Where-Object {
            $_.CommandLine -match 'ex043_macondo_panel\.py' -and $_.CommandLine -match '--experiment-id M1372_main'
        })
        $m1372Finalizer = @(Get-CimInstance Win32_Process | Where-Object { $_.CommandLine -match 'M1372_finalize\.ps1' })
        if ($m1372Runner.Count -eq 0 -and $m1372Finalizer.Count -eq 0) { break }
        Save-Status 'WAITING_FOR_M1372' ("verified active M1372 runners=$($m1372Runner.Count), finalizers=$($m1372Finalizer.Count)")
        Start-Sleep -Seconds 60
    }

    $freeze = Get-Content -LiteralPath $freezePath -Raw | ConvertFrom-Json
    foreach ($entry in $freeze.source_sha256.PSObject.Properties) {
        if (-not (Test-Path -LiteralPath $entry.Name)) { throw "frozen input missing: $($entry.Name)" }
        $actual = (Get-FileHash -Algorithm SHA256 -LiteralPath $entry.Name).Hash.ToLower()
        if ($actual -ne $entry.Value) { throw "frozen input changed: $($entry.Name)" }
    }

    $smoke = Join-Path $exp 'M1373_smoke.jsonl'
    Run-Step 'SMOKE_GENERATION' @($scriptPath,'--start-seed','137399999','--games','1','--split','smoke','--workers','1','--output',$smoke) 'M1373_smoke_generator.log'
    Run-Step 'SMOKE_VALIDATION' @((Join-Path $repo 'training\m1373_validate_smoke.py'),'--input',$smoke,'--seed','137399999') 'M1373_smoke_validation.log'

    $train = Join-Path $exp 'M1373_train.jsonl'
    $validation = Join-Path $exp 'M1373_validation.jsonl'
    $heldout = Join-Path $exp 'M1373_heldout.jsonl'
    Run-Step 'TRAIN_DATA' @($scriptPath,'--start-seed','137310000','--games','8000','--split','train','--workers','4','--output',$train) 'M1373_train_generation.log'
    Run-Step 'VALIDATION_DATA' @($scriptPath,'--start-seed','137320000','--games','1000','--split','validation','--workers','4','--output',$validation) 'M1373_validation_generation.log'
    Run-Step 'HELDOUT_DATA' @($scriptPath,'--start-seed','137330000','--games','1000','--split','heldout','--workers','4','--output',$heldout) 'M1373_heldout_generation.log'
    $models = Join-Path $exp 'M1373_models'
    Run-Step 'FITTING_FROZEN_MODELS' @($trainer,'--train',$train,'--validation',$validation,'--output',$models,'--seed','137300001') 'M1373_fit.log'
    Run-Step 'HELDOUT_EVALUATION' @($evaluator,'--heldout',$heldout,'--fit-result',(Join-Path $models 'fit.json'),'--output',(Join-Path $exp 'M1373_heldout_results.json')) 'M1373_evaluate.log'
    Save-Status 'COMPLETE' 'Frozen model pair evaluated on the preregistered heldout games.'
} catch {
    Save-Status 'FAILED' $_.Exception.Message
    exit 1
}

$ErrorActionPreference = 'Stop'
$workerPid = 34956
$repo = 'C:\GitHub\scrabble'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$statusPath = Join-Path $exp 'M1446_completion_watch.json'
$auditStdout = Join-Path $exp 'M1446_completion_audit.stdout.log'
$auditStderr = Join-Path $exp 'M1446_completion_audit.stderr.log'
$python = Join-Path $repo 'mitsake\.venv\Scripts\python.exe'

try {
    if (Get-Process -Id $workerPid -ErrorAction SilentlyContinue) {
        Wait-Process -Id $workerPid -ErrorAction SilentlyContinue
    }
    $resultPath = Join-Path $exp 'M1446_results.json'
    $state = [ordered]@{
        experiment = 'M1446'
        worker_pid = $workerPid
        worker_exited = $true
        result_present = (Test-Path -LiteralPath $resultPath)
        audit_exit_code = $null
        audit_stdout = $auditStdout
        audit_stderr = $auditStderr
    }
    if ($state.result_present) {
        $audit = Start-Process -FilePath $python `
            -ArgumentList @('scripts\m1446_completion_audit.py') `
            -WorkingDirectory (Join-Path $repo 'mitsake') `
            -RedirectStandardOutput $auditStdout `
            -RedirectStandardError $auditStderr `
            -WindowStyle Hidden -Wait -PassThru
        $state.audit_exit_code = $audit.ExitCode
        $state.audit_passed = ($audit.ExitCode -eq 0)
    } else {
        $state.audit_passed = $false
        $state.reason = 'worker exited without M1446_results.json'
    }
    $state | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $statusPath -Encoding utf8
} catch {
    [ordered]@{
        experiment = 'M1446'
        worker_pid = $workerPid
        audit_passed = $false
        error = $_.Exception.Message
    } | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $statusPath -Encoding utf8
    exit 1
}

# M-969 panel launcher (run once; no retries).
# Does not mutate docs/plan/benchmark-seeds.md (director sets INVOKED_RETIRED before Start-Process).
# Child stdout/stderr go only to M-969-named log files; never to the terminal.
# Engine and compiled native load from isolated worktree C:\GitHub\scrabble-wt-m969-score-exch.
# Shared checkout mitsake/.venv is not mutated; native .pyd is not loaded from it.

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$InformationPreference = 'SilentlyContinue'
$WarningPreference = 'SilentlyContinue'
$VerbosePreference = 'SilentlyContinue'
$DebugPreference = 'SilentlyContinue'

$repo = 'C:\GitHub\scrabble-wt-m969-score-exch'
$root = 'C:\GitHub\scrabble'
$py = 'C:\GitHub\scrabble\mitsake\.venv\Scripts\python.exe'
$iso = Join-Path $repo 'mitsake\isolated_native_site'
$exp = 'C:\GitHub\scrabble\ai-vault-scrabble\AI_Vault\experiments'
$results = Join-Path $exp 'M-969_results.json'
$trace = Join-Path $exp 'M-969_helper_trace.jsonl'
$status = Join-Path $exp 'M-969_process_status.json'
$stdoutLog = Join-Path $exp 'M-969_panel_stdout.log'
$stderrLog = Join-Path $exp 'M-969_panel_stderr.log'

function Test-OutputFileExists {
    param([string]$Path)
    return [System.IO.File]::Exists($Path)
}

$blocked = @(
    @(
        $results,
        $trace,
        $status,
        $stdoutLog,
        $stderrLog
    ) | Where-Object { Test-OutputFileExists $_ }
)

if ($blocked.Count -gt 0) {
    [Console]::Error.WriteLine('M-969 launcher refused: result/trace/status/log outputs already exist:')
    foreach ($path in $blocked) {
        [Console]::Error.WriteLine($path)
    }
    exit 2
}

if (-not [System.IO.File]::Exists((Join-Path $iso 'scrabble_native\scrabble_native.cp313-win_amd64.pyd'))) {
    [Console]::Error.WriteLine("M-969 launcher refused: isolated native .pyd missing under $iso")
    exit 2
}

$env:PYO3_PYTHON = $py
$env:SCRABBLE_ENGINE = 'rust'
$env:MITSAKE_SEARCH_PARALLEL_WORKERS = '1'
$env:MACONDO_BOT_SIM_THREADS = '1'
$env:GOMAXPROCS = '1'
$env:MACONDO_BOT_DECISION_TIMEOUT_SEC = '5.0'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM = '600'
$env:MACONDO_DEFAULT_LEXICON = 'NWL23'
$env:MACONDO_DIR = Join-Path $root '.tools\macondo-v0.13.9-localdata'
$env:MACONDO_DATA_PATH = Join-Path $root '.tools\macondo-v0.13.9-localdata\data'
$env:MACONDO_CGP_BOT_EXE = Join-Path $root '.tools\macondo-cgp-bot-v0.13.9-context-bound-m964.exe'
$env:MITSAKE_NWL23_KLV2_PATH = Join-Path $root '.tools\macondo-v0.13.9-localdata\data\lexica\gaddag\NWL23.klv2'
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = $trace
$env:MITSAKE_ISOLATED_NATIVE_SITE = $iso
$env:EX043_OPPONENT_VERSION = 'v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT'
$env:PYTHONPATH = $iso + [System.IO.Path]::PathSeparator + (Join-Path $repo 'mitsake')
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_PANEL_ALLOW_LIVE_HEAD -ErrorAction SilentlyContinue

function ConvertTo-Win32Argument {
    param([Parameter(Mandatory = $true)][AllowEmptyString()][string]$Value)
    if ($Value.Length -eq 0) {
        return '""'
    }
    if ($Value -notmatch '[ \t"]') {
        return $Value
    }
    $escaped = $Value -replace '(\\*)"', '$1$1\"'
    $escaped = $escaped -replace '(\\+)$', '$1$1'
    return '"' + $escaped + '"'
}

$scriptPath = Join-Path $repo 'mitsake\scripts\m962_outcome_blind_panel.py'
$macondoDir = Join-Path $root '.tools\macondo-v0.13.9-localdata'
$argTokens = @(
    $scriptPath,
    '--isolated-worktree',
    $repo,
    '--experiment-id',
    'M-969',
    '--base-seed',
    '20299875',
    '--games',
    '200',
    '--seat-swap-pairs',
    '--macondo-opponent',
    'macondo-elite',
    '--macondo-dir',
    $macondoDir,
    '--lexicon',
    'lexicons\nwl23.txt',
    '--search-rollout-depth',
    '2',
    '--search-rollout-depth-ms-cap',
    '5000',
    '--search-candidates',
    '12',
    '--search-trials',
    '8',
    '--search-candidate-pool',
    'equity_score_union',
    '--search-depth2-inner-eval',
    'score_exch',
    '--search-total-decision-deadline-ms',
    '5000',
    '--search-warmup-native',
    '--json-out',
    $results
)
$argumentString = ($argTokens | ForEach-Object { ConvertTo-Win32Argument $_ }) -join ' '

$utcStart = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ')
$panelExitCode = 1
$panelExited = $false
$outFs = $null
$errFs = $null
try {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $py
    $psi.Arguments = $argumentString
    $psi.WorkingDirectory = $repo
    $psi.UseShellExecute = $false
    $psi.CreateNoWindow = $true
    $psi.RedirectStandardInput = $true
    $psi.RedirectStandardOutput = $true
    $psi.RedirectStandardError = $true
    $utf8 = New-Object System.Text.UTF8Encoding $false
    $psi.StandardOutputEncoding = $utf8
    $psi.StandardErrorEncoding = $utf8

    $proc = New-Object System.Diagnostics.Process
    $proc.StartInfo = $psi
    $outFs = [System.IO.File]::Create($stdoutLog)
    $errFs = [System.IO.File]::Create($stderrLog)
    $started = $proc.Start()
    if (-not $started) {
        throw 'panel process failed to start'
    }
    $proc.StandardInput.Close()
    $outTask = $proc.StandardOutput.BaseStream.CopyToAsync($outFs)
    $errTask = $proc.StandardError.BaseStream.CopyToAsync($errFs)
    $proc.WaitForExit()
    $outTask.Wait()
    $errTask.Wait()
    if ($null -eq $proc.ExitCode) {
        throw 'panel process had no ExitCode'
    }
    $panelExitCode = [int]$proc.ExitCode
    $panelExited = $true
}
finally {
    if ($null -ne $outFs) {
        $outFs.Flush()
        $outFs.Dispose()
        $outFs = $null
    }
    if ($null -ne $errFs) {
        $errFs.Flush()
        $errFs.Dispose()
        $errFs = $null
    }
    if ($panelExited) {
        $utcEnd = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ')
        $statusObj = [ordered]@{
            experiment_id              = 'M-969'
            panel_exit_code            = $panelExitCode
            utc_start                  = $utcStart
            utc_end                    = $utcEnd
            results_json_exists        = [bool](Test-OutputFileExists $results)
            helper_trace_jsonl_exists  = [bool](Test-OutputFileExists $trace)
            process_status_json_exists = $true
            panel_stdout_log_exists    = [bool](Test-OutputFileExists $stdoutLog)
            panel_stderr_log_exists    = [bool](Test-OutputFileExists $stderrLog)
        }
        $tmp = $status + '.tmp'
        $json = $statusObj | ConvertTo-Json -Compress
        [System.IO.File]::WriteAllText($tmp, $json, [System.Text.UTF8Encoding]::new($false))
        [System.IO.File]::Move($tmp, $status)
    }
}

exit $panelExitCode

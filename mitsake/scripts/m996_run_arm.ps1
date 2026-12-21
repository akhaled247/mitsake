# M-996 per-arm panel launcher (one arm per invocation; no retries).
# Does not mutate docs/plan/benchmark-seeds.md or read game outcomes / lexicon contents.
# Child stdout/stderr only to arm-specific log files under AI_Vault/experiments/.

param(
    [ValidateSet('baseline', 'candidate')]
    [string]$Arm,

    [switch]$ValidateOnly
)

if (-not $PSBoundParameters.ContainsKey('Arm') -or [string]::IsNullOrWhiteSpace($Arm)) {
    throw 'Usage: m996_run_arm.ps1 -Arm baseline|candidate [-ValidateOnly]'
}

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'
$InformationPreference = 'SilentlyContinue'
$WarningPreference = 'SilentlyContinue'
$VerbosePreference = 'SilentlyContinue'
$DebugPreference = 'SilentlyContinue'

# --- Frozen M-996 pins (do not drift) ---
$RequiredWorktreeHead = 'cf6cd80f7ba9545256b1a399a4bfde6c51121958'
$ShaReferenceWrapper = '01c35edf2e741215e23d90d53845d2786d652d3e7e1bd8113b2b3e4d96e9de1a'
$ShaM996PanelWrapper = '3b7b80d74ae4ce9e57d1fa94da0514af9962c108aa2013c4d7e1e4cbeeae7f25'
$ShaRunBenchExternal = '3f67e6957dddd72c0143a15e7e0cdcf4bba326c21994d81ac477595dc7ed93fa'
$ShaNativePyd = 'f5e2e43cb543b582fa65d1a954e3d4486193510ff88ce802ef37871661ecbf85'
$ShaMacondoExe = '25d0cca69144b2f309fdb80ae1d56c311f6a996b06c41b1c1bd52d2c8220e070'
$ShaHelperExe = '5fd165327903aefc617ace8c9d07820555e9a77ad222aad375589ed3fd898e54'
$ShaNwl23Kwg = '3e74af981fdd974e107283f686da0fe4b7ec84ad0d825d444330c338c33b91ba'
$ShaNwl23Klv2 = '37dea945c29c3773eb4cd5a4117f3d3256c8b548cd3bf3b5ce8a219cb5e0a3fa'
$Ex043OpponentVersion = 'v0.13.9+8a2a24b+NWL23.kwg+NWL23.klv2+cgp-bot-context-bound-m964+SIMMING_BOT'
$SeedBase = 20301075
$SeedLast = 20301094
$SeedClusters = 20
$GamesPerArm = 40
$SearchCandidates = 6
$SearchTrialsBaseline = 4
$SearchTrialsCandidate = 64

$mitsakeDir = Split-Path -Path $PSScriptRoot -Parent
$root = Split-Path -Path $mitsakeDir -Parent
$worktree = 'C:\GitHub\scrabble-wt-m964-helper-deadline'
$exp = Join-Path $root 'ai-vault-scrabble\AI_Vault\experiments'
$macondoDir = Join-Path $root '.tools\macondo-v0.13.9-localdata'
$macondoData = Join-Path $macondoDir 'data'
$macondoExe = Join-Path $macondoDir 'macondo.exe'
$helperExe = Join-Path $root '.tools\macondo-cgp-bot-v0.13.9-context-bound-m964.exe'
$nwl23Kwg = Join-Path $macondoData 'lexica\gaddag\NWL23.kwg'
$nwl23Klv2 = Join-Path $macondoData 'lexica\gaddag\NWL23.klv2'
$nwl23Text = Join-Path $worktree 'mitsake\lexicons\nwl23.txt'
$py = Join-Path $worktree 'mitsake\.venv\Scripts\python.exe'
$referenceWrapper = Join-Path $worktree 'mitsake\scripts\m962_outcome_blind_panel.py'
$panelWrapper = Join-Path $root 'mitsake\scripts\m996_paired_panel.py'
$runBenchExternal = Join-Path $worktree 'mitsake\scripts\run_bench_external.py'
$nativePyd = Join-Path $worktree 'mitsake\.venv\Lib\site-packages\scrabble_native\scrabble_native.cp313-win_amd64.pyd'
$seedRegistry = Join-Path $root 'docs\plan\benchmark-seeds.md'

$experimentId = "M-996-$Arm"
$searchTrials = if ($Arm -eq 'baseline') { $SearchTrialsBaseline } else { $SearchTrialsCandidate }

$results = Join-Path $exp "M-996_${Arm}_results.json"
$turns = Join-Path $exp "M-996_${Arm}_turns.jsonl"
$trace = Join-Path $exp "M-996_${Arm}_helper_trace.jsonl"
$stdoutLog = Join-Path $exp "M-996_${Arm}_stdout.log"
$stderrLog = Join-Path $exp "M-996_${Arm}_stderr.log"
$processStatus = Join-Path $exp "M-996_${Arm}_process_status.json"

function Test-OutputFileExists {
    param([string]$Path)
    return [System.IO.File]::Exists($Path)
}

function Assert-PathExists {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Label
    )
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "M-996 preflight failed: missing $Label"
    }
}

function Assert-FileSha256 {
    param(
        [Parameter(Mandatory = $true)][string]$Path,
        [Parameter(Mandatory = $true)][string]$Expected,
        [Parameter(Mandatory = $true)][string]$Label
    )
    if (-not (Test-Path -LiteralPath $Path)) {
        throw "M-996 preflight failed: missing $Label"
    }
    $actual = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $Expected.ToLowerInvariant()) {
        throw "M-996 preflight failed: $Label sha256 mismatch"
    }
}

function Get-M996SeedRegistryRow {
    param([Parameter(Mandatory = $true)][string]$RegistryPath)
    if (-not (Test-Path -LiteralPath $RegistryPath)) {
        throw 'M-996 preflight failed: seed registry missing'
    }
    $text = [System.IO.File]::ReadAllText($RegistryPath)
    foreach ($line in $text -split "`n") {
        if ($line.StartsWith("| $SeedBase |")) {
            $parts = @($line.Trim().Trim('|').Split('|') | ForEach-Object { $_.Trim() })
            return [ordered]@{
                Base     = $parts[0]
                Clusters = $parts[1]
                Last     = $parts[2]
                Status   = $parts[3]
            }
        }
    }
    return $null
}

function Assert-M996SeedRegistry {
    param([bool]$AllowReserved)
    $row = Get-M996SeedRegistryRow -RegistryPath $seedRegistry
    if ($null -eq $row) {
        throw 'M-996 preflight failed: seed registry row for 20301075 missing'
    }
    if ($row.Base -ne "$SeedBase") {
        throw 'M-996 preflight failed: seed base mismatch'
    }
    if ($row.Clusters -ne "$SeedClusters") {
        throw 'M-996 preflight failed: seed cluster count mismatch'
    }
    if ($row.Last -ne "$SeedLast") {
        throw 'M-996 preflight failed: seed last-id mismatch'
    }
    $status = $row.Status
    if ($AllowReserved) {
        if ($status -ne 'INVOKED_RETIRED' -and $status -ne 'RESERVED_NOT_INVOKED') {
            throw 'M-996 preflight failed: seed status must be INVOKED_RETIRED or RESERVED_NOT_INVOKED'
        }
    }
    elseif ($status -ne 'INVOKED_RETIRED') {
        throw 'M-996 preflight failed: seed status must be INVOKED_RETIRED'
    }
}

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

function Invoke-M996Preflight {
    param([bool]$AllowReservedSeed)
    if (-not (Test-Path -LiteralPath $worktree)) {
        throw 'M-996 preflight failed: worktree missing'
    }
    $head = (& git -C $worktree rev-parse HEAD).Trim()
    if ($LASTEXITCODE -ne 0) {
        throw 'M-996 preflight failed: worktree HEAD unreadable'
    }
    if ($head -ne $RequiredWorktreeHead) {
        throw 'M-996 preflight failed: worktree HEAD mismatch'
    }
    Assert-PathExists -Path $py -Label 'worktree venv python'
    Assert-FileSha256 -Path $referenceWrapper -Expected $ShaReferenceWrapper -Label 'worktree reference wrapper'
    Assert-FileSha256 -Path $panelWrapper -Expected $ShaM996PanelWrapper -Label 'M-996 panel wrapper'
    Assert-FileSha256 -Path $runBenchExternal -Expected $ShaRunBenchExternal -Label 'run_bench_external.py'
    Assert-FileSha256 -Path $nativePyd -Expected $ShaNativePyd -Label 'native extension pyd'
    Assert-FileSha256 -Path $macondoExe -Expected $ShaMacondoExe -Label 'macondo.exe'
    Assert-FileSha256 -Path $helperExe -Expected $ShaHelperExe -Label 'macondo helper exe'
    Assert-FileSha256 -Path $nwl23Kwg -Expected $ShaNwl23Kwg -Label 'NWL23.kwg'
    Assert-FileSha256 -Path $nwl23Klv2 -Expected $ShaNwl23Klv2 -Label 'NWL23.klv2'
    Assert-PathExists -Path $nwl23Text -Label 'NWL23 lexicon text path'
    Assert-PathExists -Path $macondoData -Label 'MACONDO_DIR data child'
    Assert-M996SeedRegistry -AllowReserved:$AllowReservedSeed
    foreach ($path in @($results, $turns, $trace, $stdoutLog, $stderrLog, $processStatus)) {
        if (Test-OutputFileExists $path) {
            throw "M-996 preflight failed: output already exists: $path"
        }
    }
}

Invoke-M996Preflight -AllowReservedSeed:$ValidateOnly.IsPresent

if ($ValidateOnly) {
    Write-Output "M-996 $Arm preflight PASS"
    exit 0
}

$env:PYO3_PYTHON = $py
$env:PYTHONPATH = Join-Path $worktree 'mitsake'
$env:SCRABBLE_ENGINE = 'rust'
$env:MITSAKE_SEARCH_PARALLEL_WORKERS = '1'
$env:MACONDO_BOT_SIM_THREADS = '1'
$env:GOMAXPROCS = '1'
$env:MACONDO_BOT_DECISION_TIMEOUT_SEC = '2.5'
$env:MACONDO_CGP_BOT_TIMEOUT_SIM = '600'
$env:MACONDO_DEFAULT_LEXICON = 'NWL23'
$env:MACONDO_DIR = $macondoDir
$env:MACONDO_DATA_PATH = $macondoData
$env:MACONDO_CGP_BOT_EXE = $helperExe
$env:MITSAKE_NWL23_KLV2_PATH = $nwl23Klv2
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = $trace
$env:EX043_OPPONENT_VERSION = $Ex043OpponentVersion
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue

$argTokens = @(
    $panelWrapper,
    '--isolated-worktree',
    $worktree,
    '--experiment-id',
    $experimentId,
    '--base-seed',
    "$SeedBase",
    '--games',
    "$GamesPerArm",
    '--seat-swap-pairs',
    '--macondo-opponent',
    'macondo-elite',
    '--macondo-dir',
    $macondoDir,
    '--lexicon',
    'lexicons\nwl23.txt',
    '--search-candidates',
    "$SearchCandidates",
    '--search-trials',
    "$searchTrials",
    '--search-rollout-depth',
    '1',
    '--search-rollout-utility',
    'legacy',
    '--search-reply-eval',
    'max_score',
    '--search-total-decision-deadline-ms',
    '2500',
    '--search-warmup-native',
    '--search-exact-endgame-tile-threshold',
    '6',
    '--turn-jsonl-out',
    $turns,
    '--include-search-rack-in-turns',
    '--include-search-public-views-in-turns',
    '--json-out',
    $results
)
$argumentString = ($argTokens | ForEach-Object { ConvertTo-Win32Argument $_ }) -join ' '

$utcStart = [DateTime]::UtcNow.ToString('yyyy-MM-ddTHH:mm:ssZ')
$panelExitCode = 1
$panelPid = $null
$panelExited = $false
$outFs = $null
$errFs = $null
try {
    $psi = New-Object System.Diagnostics.ProcessStartInfo
    $psi.FileName = $py
    $psi.Arguments = $argumentString
    $psi.WorkingDirectory = $worktree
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
        throw 'M-996 panel process failed to start'
    }
    $panelPid = $proc.Id
    $proc.StandardInput.Close()
    $outTask = $proc.StandardOutput.BaseStream.CopyToAsync($outFs)
    $errTask = $proc.StandardError.BaseStream.CopyToAsync($errFs)
    $proc.WaitForExit()
    $outTask.Wait()
    $errTask.Wait()
    if ($null -eq $proc.ExitCode) {
        throw 'M-996 panel process had no ExitCode'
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
            utc_start                 = $utcStart
            utc_end                   = $utcEnd
            pid                       = $panelPid
            exit_code                 = $panelExitCode
            results_json_exists       = [bool](Test-OutputFileExists $results)
            turns_jsonl_exists        = [bool](Test-OutputFileExists $turns)
            helper_trace_jsonl_exists = [bool](Test-OutputFileExists $trace)
            stdout_log_exists         = [bool](Test-OutputFileExists $stdoutLog)
            stderr_log_exists         = [bool](Test-OutputFileExists $stderrLog)
        }
        $tmp = $processStatus + '.tmp'
        $json = $statusObj | ConvertTo-Json -Compress
        [System.IO.File]::WriteAllText($tmp, $json, [System.Text.UTF8Encoding]::new($false))
        [System.IO.File]::Move($tmp, $processStatus)
    }
}

exit $panelExitCode
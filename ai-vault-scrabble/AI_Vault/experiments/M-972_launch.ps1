# Research-only M-972 launcher. Never pass -Panel before a passing smoke audit
# and an explicit, immediately-prior INVOKED_RETIRED seed-registry transition.
param([switch]$Panel)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$root = 'C:\GitHub\scrabble'
$repo = 'C:\GitHub\scrabble-wt-m972-fast-ml'
$exp = Join-Path $root 'ai-vault-scrabble\AI_Vault\experiments'
$bridge = Join-Path $root '.tools\m972-bridge'
$macondo = Join-Path $root '.tools\macondo-m972-14c080b'
$data = Join-Path $root '.tools\macondo-v0.13.8'
$site = Join-Path $repo 'mitsake\isolated_native_site'
$py = Join-Path $root 'mitsake\.venv\Scripts\python.exe'
$freeze = Join-Path $exp 'M-972_candidate_freeze_manifest.json'
$manifest = Get-Content -Raw -LiteralPath $freeze | ConvertFrom-Json
if ($manifest.opponent_commit -ne '14c080b576080ab38d090bfd238a83092f7f59d3') {
    throw 'Wrong frozen opponent commit'
}
foreach ($entry in $manifest.files.PSObject.Properties) {
    $item = $entry.Value
    if (-not [System.IO.File]::Exists($item.path)) { throw "Missing $($item.path)" }
    $actual = (Get-FileHash -LiteralPath $item.path -Algorithm SHA256).Hash.ToLowerInvariant()
    if ($actual -ne $item.sha256) { throw "Hash mismatch: $($entry.Name)" }
}
$head = (git -C $repo rev-parse HEAD).Trim()
if ($head -ne $manifest.candidate_head) { throw 'Candidate HEAD mismatch' }
$diff = (git -C $repo diff --binary -- mitsake/scrabble_native/src/search.rs | git hash-object --stdin).Trim()
if ($diff -ne $manifest.candidate_diff_git_blob) { throw 'Candidate patch mismatch' }
$status = @(git -C $repo status --porcelain --untracked-files=no)
if ($status.Count -ne 1 -or $status[0] -ne ' M mitsake/scrabble_native/src/search.rs') {
    throw "Candidate tracked-tree status mismatch: $status"
}
if ($Panel) {
    if (-not [System.IO.File]::Exists((Join-Path $exp 'M-972_smoke_integrity.json'))) {
        throw 'Missing independent passing smoke integrity audit'
    }
    $audit = Get-Content -Raw -LiteralPath (Join-Path $exp 'M-972_smoke_integrity.json') | ConvertFrom-Json
    if ($audit.overall -ne 'pass') { throw 'Smoke integrity did not pass' }
    $registry = Get-Content -Raw -LiteralPath (Join-Path $root 'docs\plan\benchmark-seeds.md')
    if ($registry -notmatch '20300175.{1,140}20300274.{1,140}INVOKED_RETIRED') {
        throw 'Official M-972 seed row not INVOKED_RETIRED'
    }
    $prefix = 'M-972'
    $seed = '20300175'
    $games = '200'
} else {
    $prefix = 'M-972_smoke_97200001'
    $seed = '97200001'
    $games = '1'
}
$out = Join-Path $exp ($prefix + '_panel_stdout.log')
$err = Join-Path $exp ($prefix + '_panel_stderr.log')
$result = Join-Path $exp ($prefix + '_results.json')
$trace = Join-Path $exp ($prefix + '_helper_trace.jsonl')
$processStatus = Join-Path $exp ($prefix + '_process_status.json')
foreach ($output in @($out, $err, $result, $trace, $processStatus)) {
    if ([System.IO.File]::Exists($output)) { throw "Refusing existing output $output" }
}
$env:PYTHONPATH = (Join-Path $repo 'mitsake') + [System.IO.Path]::PathSeparator + $site
$env:PYO3_PYTHON = $py
$env:SCRABBLE_ENGINE = 'rust'
$env:MITSAKE_SEARCH_PARALLEL_WORKERS = '1'
$env:MACONDO_BOT_SIM_THREADS = '1'
$env:GOMAXPROCS = '1'
$env:MACONDO_BOT_DECISION_TIMEOUT_SEC = '10.0'
$env:MACONDO_CGP_BOT_TIMEOUT = '20'
$env:MACONDO_DEFAULT_LEXICON = 'NWL23'
$env:MACONDO_DIR = $macondo
$env:MACONDO_DATA_PATH = Join-Path $data 'data'
$env:MACONDO_CGP_BOT_EXE = Join-Path $bridge 'macondo-cgp-bot.exe'
$env:MITSAKE_NWL23_KLV2_PATH = Join-Path $data 'data\lexica\gaddag\NWL23.klv2'
$env:MITSAKE_MACONDO_HELPER_TRACE_JSONL = $trace
$env:MITSAKE_ISOLATED_NATIVE_SITE = $site
$env:EX043_OPPONENT_VERSION = 'v0.13.8-lineage+14c080b576080ab38d090bfd238a83092f7f59d3+NWL23+FAST_ML_BOT'
Remove-Item Env:MACONDO_BOT_MASTER_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MACONDO_BOT_SEED -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_PANEL_ALLOW_LIVE_HEAD -ErrorAction SilentlyContinue
Remove-Item Env:MITSAKE_MACONDO_HELPER_CPU_LIMIT_SEC -ErrorAction SilentlyContinue
$argsList = @(
    (Join-Path $exp 'M-972_outcome_blind_panel.py'),
    '--isolated-worktree', $repo,
    '--experiment-id', 'M-972',
    '--base-seed', $seed,
    '--games', $games,
    '--macondo-opponent', 'macondo-fast-ml',
    '--macondo-dir', $macondo,
    '--lexicon', 'lexicons\nwl23.txt',
    '--search-rollout-depth', '2',
    '--search-rollout-depth-ms-cap', '10000',
    '--search-candidates', '6',
    '--search-trials', '4',
    '--search-candidate-pool', 'equity',
    '--search-total-decision-deadline-ms', '10000',
    '--search-warmup-native',
    '--json-out', $result
)
if ($Panel) { $argsList += '--seat-swap-pairs' }
function Quote-Arg([string]$arg) {
    if ($arg -notmatch '[\s"]') { return $arg }
    return '"' + ($arg -replace '(\\*)"', '$1$1\"' -replace '(\\+)$', '$1$1') + '"'
}
$psi = New-Object System.Diagnostics.ProcessStartInfo
$psi.FileName = $py
$psi.Arguments = ($argsList | ForEach-Object { Quote-Arg $_ }) -join ' '
$psi.WorkingDirectory = $repo
$psi.UseShellExecute = $false
$psi.CreateNoWindow = $true
$psi.RedirectStandardOutput = $true
$psi.RedirectStandardError = $true
$psi.RedirectStandardInput = $true
$psi.StandardOutputEncoding = New-Object System.Text.UTF8Encoding($false)
$psi.StandardErrorEncoding = New-Object System.Text.UTF8Encoding($false)
$proc = New-Object System.Diagnostics.Process
$proc.StartInfo = $psi
$stdout = $null
$stderr = $null
$startUtc = [DateTime]::UtcNow
try {
    $stdout = [System.IO.File]::Create($out)
    $stderr = [System.IO.File]::Create($err)
    if (-not $proc.Start()) { throw 'Panel process did not start' }
    $proc.StandardInput.Close()
    $outTask = $proc.StandardOutput.BaseStream.CopyToAsync($stdout)
    $errTask = $proc.StandardError.BaseStream.CopyToAsync($stderr)
    $capMs = if ($Panel) { 57600000 } else { 3600000 }
    if (-not $proc.WaitForExit($capMs)) {
        $proc.Kill()
        $proc.WaitForExit()
        throw "Panel exceeded $capMs ms"
    }
    $outTask.Wait()
    $errTask.Wait()
} finally {
    if ($null -ne $stdout) { $stdout.Flush(); $stdout.Dispose() }
    if ($null -ne $stderr) { $stderr.Flush(); $stderr.Dispose() }
    $record = [ordered]@{
        experiment_id = 'M-972'
        mode = if ($Panel) { 'official' } else { 'nonofficial_smoke' }
        exit_code = if ($proc.HasExited) { $proc.ExitCode } else { $null }
        utc_start = $startUtc.ToString('o')
        utc_end = [DateTime]::UtcNow.ToString('o')
        results_exists = [System.IO.File]::Exists($result)
        trace_exists = [System.IO.File]::Exists($trace)
    }
    [System.IO.File]::WriteAllText($processStatus, ($record | ConvertTo-Json -Compress))
}
exit $proc.ExitCode

param(
    [Parameter(Mandatory=$true)]
    [ValidateSet('smoke','main')]
    [string]$Phase
)
$ErrorActionPreference = 'Stop'
$repo = 'C:\GitHub\scrabble'
$engine = Join-Path $repo 'mitsake'
$exp = Join-Path $repo 'ai-vault-scrabble\AI_Vault\experiments'
$python = Join-Path $engine '.venv\Scripts\python.exe'
$analysisTool = Join-Path $engine 'scripts\m1331_panel_tools.py'
if ($Phase -eq 'smoke') {
    $base = 20303050
    $clusters = 1
    $games = 2
    $prefix = 'M1331_smoke'
} else {
    $base = 20303010
    $clusters = 40
    $games = 80
    $prefix = 'M1331_main'
}
function Run-Arm([string]$Stem, [bool]$Candidate) {
    $suffixes = @('panel.json','progress.jsonl','turns.jsonl','stdout.log','stderr.log','process.json')
    foreach ($suffix in $suffixes) {
        $path = Join-Path $exp "${Stem}_$suffix"
        if (Test-Path -LiteralPath $path) { throw "output collision: $path" }
    }
    $args = @(
        '-u','scripts/ex043_macondo_panel.py','--base-seed',"$base",'--games',"$games",
        '--seat-swap-pairs','--preserve-agent-racks',
        '--macondo-dir','C:\GitHub\scrabble\.tools\macondo-v1.0.8\unpacked',
        '--macondo-exe','C:\GitHub\scrabble\.tools\macondo-v1.0.8\unpacked\macondo-zig.exe',
        '--macondo-opponent','macondo-zig-auto','--opponent-version','macondo-zig-v1.0.8+NWL23',
        '--siu-model','macondo-tf','--siu-threads','4','--siu-onnx-threads','4','--siu-movetime-ms','2000',
        '--search-workers','4','--search-trials','4','--search-candidates','6','--search-rollout-depth','1',
        '--search-total-decision-deadline-ms','2000','--search-decision-deadline-reserve-ms','20',
        '--search-cooperative-movegen-deadline','--search-warmup-native','--include-search-public-views-in-turns',
        '--experiment-id',$Stem,'--json-out',(Join-Path $exp "${Stem}_panel.json"),
        '--progress-jsonl-out',(Join-Path $exp "${Stem}_progress.jsonl"),
        '--turn-jsonl-out',(Join-Path $exp "${Stem}_turns.jsonl")
    )
    if ($Candidate) { $args += '--search-skip-sole-feasible-guard' }
    $p = Start-Process -FilePath $python -ArgumentList $args -WorkingDirectory $engine -WindowStyle Hidden `
        -RedirectStandardOutput (Join-Path $exp "${Stem}_stdout.log") `
        -RedirectStandardError (Join-Path $exp "${Stem}_stderr.log") -PassThru
    [pscustomobject]@{ experiment=$Stem; process_id=$p.Id; base_seed=$base; clusters=$clusters; candidate=$Candidate } |
        ConvertTo-Json -Compress | Set-Content -LiteralPath (Join-Path $exp "${Stem}_process.json") -Encoding utf8
    Wait-Process -Id $p.Id
    if (!(Test-Path -LiteralPath (Join-Path $exp "${Stem}_panel.json"))) { throw "$Stem produced no panel JSON" }
    if ((Get-Item -LiteralPath (Join-Path $exp "${Stem}_stderr.log")).Length) { throw "$Stem wrote stderr" }
}
Run-Arm "${prefix}_control" $false
Run-Arm "${prefix}_candidate" $true
& $python $analysisTool audit "${prefix}_control" false $base $clusters
if ($LASTEXITCODE) { throw "$Phase control blind audit failed" }
& $python $analysisTool audit "${prefix}_candidate" true $base $clusters
if ($LASTEXITCODE) { throw "$Phase candidate blind audit failed" }
if ($Phase -eq 'main') {
    & $python $analysisTool analyze 'M1331_main_control' 'M1331_main_candidate' $base $clusters
    if ($LASTEXITCODE) { throw 'M1331 analysis failed' }
}

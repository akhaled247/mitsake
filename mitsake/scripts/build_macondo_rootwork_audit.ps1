$ErrorActionPreference = 'Stop'

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
$helperDir = Join-Path $repoRoot 'mitsake\cmd\macondo-cgp-bot-v0.13.9-instrumented'
$moduleCache = (& go env GOMODCACHE).Trim()
$moduleSource = Join-Path $moduleCache 'github.com\domino14\macondo@v0.13.9'
$helperSource = Join-Path $helperDir 'main.go'
$outputExe = Join-Path $repoRoot '.tools\macondo-cgp-bot-v0.13.9-root-work-audit.exe'

if (-not (Test-Path -LiteralPath (Join-Path $moduleSource 'ai\bot\bot_player.go'))) { throw "Pinned Macondo source not found: $moduleSource" }
if (-not (Test-Path -LiteralPath $helperSource)) { throw "Helper source not found: $helperSource" }

$overlayRoot = Join-Path $env:TEMP ("mitsake-root-work-overlay-" + [guid]::NewGuid().ToString('N'))
New-Item -ItemType Directory -Path $overlayRoot | Out-Null
$moduleCopy = Join-Path $overlayRoot 'macondo'
Copy-Item -LiteralPath $moduleSource -Destination $moduleCopy -Recurse
Get-ChildItem -LiteralPath $moduleCopy -File -Recurse | ForEach-Object { $_.IsReadOnly = $false }
$botCopy = Join-Path $moduleCopy 'ai\bot\bot_player.go'
$helperOverlay = Join-Path $overlayRoot 'main.go'
$overlayJson = Join-Path $overlayRoot 'overlay.json'
$modFile = Join-Path $overlayRoot 'rootwork.mod'
$sumFile = Join-Path $overlayRoot 'rootwork.sum'

$botText = Get-Content -LiteralPath $botCopy -Raw
$botText = [regex]::Replace($botText, '(?m)^import \(', "import (`r`n`t`"encoding/json`"", 1)
$botText += @'

// RootWorkStatsJSON exposes the existing per-root SIMMING iteration counters for a local audit helper.
func (p *BotTurnPlayer) RootWorkStatsJSON() string {
	if p.simmer == nil {
		return "[]"
	}
	b, err := json.Marshal(p.simmer.CandidateStats())
	if err != nil {
		return "[]"
	}
	return string(b)
}
'@
[System.IO.File]::WriteAllText($botCopy, $botText, [System.Text.UTF8Encoding]::new($false))

$helperText = Get-Content -LiteralPath $helperSource -Raw
$needle = "`tdesc := strings.TrimSpace(m.ShortDescription())"
$insert = @'
	if os.Getenv("MACONDO_BOT_ROOT_WORK_STATS") == "1" {
		fmt.Printf("ROOT_STATS_JSON:%s\n", tp.RootWorkStatsJSON())
	}
	desc := strings.TrimSpace(m.ShortDescription())
'@
if (-not $helperText.Contains($needle)) { throw 'Could not locate helper output insertion point.' }
$helperText = $helperText.Replace($needle, $insert.TrimEnd("`r", "`n"))
$oldContext = '(?m)^\tctx, cancel := context\.WithTimeout\(context\.Background\(\), time\.Duration\(maxTime\)\*time\.Second\)\r?\n\tdefer cancel\(\)\r?\n'
if (-not [regex]::IsMatch($helperText, $oldContext)) { throw 'Could not locate decision context initialization.' }
$helperText = [regex]::Replace($helperText, $oldContext, '', 1)
$recalc = '(?m)^\ttp\.RecalculateBoard\(\)\r?\n'
if (-not [regex]::IsMatch($helperText, $recalc)) { throw 'Could not locate bot state preparation.' }
$contextAfterSetup = "`ttp.RecalculateBoard()`r`n`r`n`tctx, cancel := context.WithTimeout(context.Background(), time.Duration(maxTime)*time.Second)`r`n`tdefer cancel()`r`n"
$helperText = [regex]::Replace($helperText, $recalc, $contextAfterSetup, 1)
Set-Content -LiteralPath $helperOverlay -Value $helperText -Encoding utf8

$overlayMap = @{}
$overlayMap[$helperSource] = $helperOverlay
$overlayText = @{ Replace = $overlayMap } | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText($overlayJson, $overlayText, [System.Text.UTF8Encoding]::new($false))

Copy-Item -LiteralPath (Join-Path $helperDir 'go.mod') -Destination $modFile
Copy-Item -LiteralPath (Join-Path $helperDir 'go.sum') -Destination $sumFile
Push-Location $helperDir
& go mod edit "-modfile=$modFile" "-replace=github.com/domino14/macondo=$moduleCopy"
try {
	if ($LASTEXITCODE -ne 0) { throw "go mod edit failed with exit code $LASTEXITCODE" }
} finally {
	Pop-Location
}

Push-Location $helperDir
try {
	& go build "-modfile=$modFile" -overlay $overlayJson -o $outputExe .
	if ($LASTEXITCODE -ne 0) { throw "go build failed with exit code $LASTEXITCODE" }
} finally {
	Pop-Location
}

Get-Item -LiteralPath $outputExe | Select-Object FullName, Length, LastWriteTime

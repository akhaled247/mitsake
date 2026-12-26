param(
    [Parameter(Mandatory)][string]$Brief,
    [Parameter(Mandatory)][ValidateSet('Luna','OpenCode')][string]$Manager,
    [Parameter(Mandatory)][string]$Model
)
$ErrorActionPreference = 'Stop'
$launcher = 'C:\GitHub\opencode-free-setup\opencode.cmd'
if ($Model -notmatch '^opencode/[a-z0-9.-]+(?:#[a-z0-9.-]+)?$') {
    throw 'An explicit OpenCode model ID is required.'
}
$available = & $launcher models
if ($LASTEXITCODE -ne 0 -or ($Model.Split('#')[0] -notin $available)) {
    throw "Model is unavailable: $Model"
}
$briefPath = (Resolve-Path -LiteralPath $Brief).Path
if (-not (Test-Path -LiteralPath $briefPath -PathType Leaf)) {
    throw 'The cleared brief must be an existing file.'
}
$briefContent = Get-Content -LiteralPath $briefPath -Raw -Encoding utf8
if (-not $briefContent.Trim()) { throw 'The cleared brief is empty.' }
$role = if ($Manager -eq 'OpenCode') { 'manager' } else { 'implementer' }
$prompt = if ($role -eq 'manager') {
    "Act as project manager. Use only the cleared brief below. Return one prioritized task, acceptance criteria, and feasible verification. Do not use tools or inspect other files.`n`n--- CLEARED BRIEF ---`n$briefContent"
} else {
    "Act as code implementer. Use only the cleared brief below. Return a unified diff and concise verification note. Do not use tools or inspect other files.`n`n--- CLEARED BRIEF ---`n$briefContent"
}
$temp = New-Item -ItemType Directory -Path (Join-Path $env:TEMP ("luna-opencode-" + [guid]::NewGuid()))
$oldConfig = $env:OPENCODE_CONFIG_CONTENT
try {
    # Open a private server so the deny policy reaches this invocation rather than a
    # previously running shared OpenCode service. The brief is inline prompt text.
    $denyConfig = @{
        '$schema' = 'https://opencode.ai/config.json'
        permissions = @(
            @{ action = '*'; resource = '*'; effect = 'deny' }
        )
        policies = @(
            @{ action = 'tool.use'; resource = '*'; effect = 'deny' }
        )
    } | ConvertTo-Json -Depth 6 -Compress
    $env:OPENCODE_CONFIG_CONTENT = $denyConfig
    Push-Location $temp.FullName
    try {
        $output = & $launcher run --standalone --archived --agent build --model $Model -- $prompt
        if ($LASTEXITCODE -ne 0 -or -not ($output -join '').Trim()) {
            throw "OpenCode returned no usable $role response (exit $LASTEXITCODE)."
        }
        $output
    } finally { Pop-Location }
} finally {
    $env:OPENCODE_CONFIG_CONTENT = $oldConfig
    Remove-Item -LiteralPath $temp.FullName -ErrorAction SilentlyContinue
}

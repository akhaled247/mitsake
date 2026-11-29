param(
    [Parameter(Mandatory=$true)][int]$ParentPid,
    [Parameter(Mandatory=$true)][string]$ReadyPath,
    [Parameter(Mandatory=$true)][string]$StopPath,
    [Parameter(Mandatory=$true)][string]$EventsPath,
    [Parameter(Mandatory=$true)][string]$StatusPath
)

$ErrorActionPreference = 'Stop'
$startSource = "M771Start_$PID"
$stopSource = "M771Stop_$PID"
$targetName = 'm771_process_probe_child.exe'
$startCount = 0
$stopCount = 0
$listenerError = $null

function Write-MatchingEvent($eventRecord, [string]$kind) {
    $data = $eventRecord.SourceEventArgs.NewEvent
    if ([string]$data.ProcessName -ine $targetName) { return }
    if ([int]$data.ParentProcessID -ne $ParentPid) { return }
    $row = [ordered]@{
        kind = $kind
        pid = [int]$data.ProcessID
        parent_pid = [int]$data.ParentProcessID
        process_name = [string]$data.ProcessName
        time_created_100ns = [string]$data.TIME_CREATED
    }
    if ($kind -eq 'stop') { $row.exit_status = [int]$data.ExitStatus }
    Add-Content -LiteralPath $EventsPath -Value (ConvertTo-Json -Compress -InputObject $row) -Encoding utf8
    if ($kind -eq 'start') { $script:startCount++ } else { $script:stopCount++ }
}

try {
    Register-CimIndicationEvent -Namespace root/cimv2 -Query 'SELECT * FROM Win32_ProcessStartTrace' -SourceIdentifier $startSource | Out-Null
    Register-CimIndicationEvent -Namespace root/cimv2 -Query 'SELECT * FROM Win32_ProcessStopTrace' -SourceIdentifier $stopSource | Out-Null
    Set-Content -LiteralPath $ReadyPath -Value "ready:$PID" -Encoding ascii

    while (-not (Test-Path -LiteralPath $StopPath)) {
        $queued = @(
            (Get-Event -SourceIdentifier $startSource -ErrorAction SilentlyContinue)
            (Get-Event -SourceIdentifier $stopSource -ErrorAction SilentlyContinue)
        )
        foreach ($eventRecord in $queued) {
            if ($eventRecord.SourceIdentifier -eq $startSource) { Write-MatchingEvent $eventRecord 'start' }
            elseif ($eventRecord.SourceIdentifier -eq $stopSource) { Write-MatchingEvent $eventRecord 'stop' }
            Remove-Event -EventIdentifier $eventRecord.EventIdentifier -ErrorAction SilentlyContinue
        }
        Start-Sleep -Milliseconds 2
    }

    # Drain delayed WMI delivery after the fixture has stopped spawning children.
    $drainUntil = [DateTime]::UtcNow.AddSeconds(2)
    do {
        $queued = @(
            (Get-Event -SourceIdentifier $startSource -ErrorAction SilentlyContinue)
            (Get-Event -SourceIdentifier $stopSource -ErrorAction SilentlyContinue)
        )
        foreach ($eventRecord in $queued) {
            if ($eventRecord.SourceIdentifier -eq $startSource) { Write-MatchingEvent $eventRecord 'start' }
            elseif ($eventRecord.SourceIdentifier -eq $stopSource) { Write-MatchingEvent $eventRecord 'stop' }
            Remove-Event -EventIdentifier $eventRecord.EventIdentifier -ErrorAction SilentlyContinue
        }
        Start-Sleep -Milliseconds 10
    } while ([DateTime]::UtcNow -lt $drainUntil)
}
catch {
    $listenerError = $_.Exception.ToString()
    Set-Content -LiteralPath $ReadyPath -Value "error:$listenerError" -Encoding utf8
}
finally {
    Unregister-Event -SourceIdentifier $startSource -ErrorAction SilentlyContinue
    Unregister-Event -SourceIdentifier $stopSource -ErrorAction SilentlyContinue
    $status = [ordered]@{
        parent_pid = $ParentPid
        target_name = $targetName
        start_events = $startCount
        stop_events = $stopCount
        listener_error = $listenerError
    }
    Set-Content -LiteralPath $StatusPath -Value (ConvertTo-Json -Depth 4 -InputObject $status) -Encoding utf8
}

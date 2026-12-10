param(
    [Parameter(Mandatory=$true)][string]$WorkPath,
    [Parameter(Mandatory=$true)][int[]]$WorkerIds,
    [int]$PreviousSaver
)
$ErrorActionPreference = 'Stop'
$workRoot = (Resolve-Path -LiteralPath $WorkPath).Path
$repo = Join-Path $workRoot 'GAME'
$python = Join-Path $workRoot 'reconstruction-env/Scripts/python.exe'
$snapshot = Join-Path $repo 'tools/gallery/checkpoint-actors.py'
$lockPath = Join-Path $workRoot 'actor-checkpoint.lock'
if ($PreviousSaver) {
    $previous = Get-Process -Id $PreviousSaver -ErrorAction SilentlyContinue
    if ($previous) {$previous.WaitForExit()}
}
$lock = [IO.File]::Open($lockPath,'OpenOrCreate','ReadWrite','None')
try {
    $workers = @($WorkerIds | ForEach-Object {Get-Process -Id $_ -ErrorAction SilentlyContinue})
    $root = Join-Path $workRoot 'actor-drafts'
    $lastCount = 0
    $lastSave = [datetime]::MinValue
    do {
        if ((git -C $repo branch --show-current) -ne 'actor-production') {throw 'Production branch changed'}
        $live = @($workers | Where-Object {-not $_.HasExited}).Count -gt 0
        $count = @(Get-ChildItem -LiteralPath $root -Recurse -File -Filter '*.glb').Count
        $due = (($count-$lastCount) -ge 10) -or (([datetime]::UtcNow-$lastSave).TotalMinutes -ge 10) -or (-not $live)
        if ($due) {
            & $python $snapshot $workRoot
            if ($LASTEXITCODE) {throw 'Could not snapshot completed files'}
            git -C $repo add -- actor-production
            if ($LASTEXITCODE) {throw 'Could not stage snapshot'}
            git -C $repo diff --cached --quiet -- actor-production
            if ($LASTEXITCODE -eq 1) {
                git -C $repo commit --quiet --only -m "Save actor production progress ($count local GLBs)" -- actor-production
                if ($LASTEXITCODE) {throw 'Could not commit snapshot'}
            } elseif ($LASTEXITCODE) {throw 'Could not inspect snapshot'}
            git -C $repo push --quiet origin actor-production
            if ($LASTEXITCODE) {Write-Warning 'Push failed. The local commit remains available.'}
            $lastSave=[datetime]::UtcNow
            $lastCount=$count
        }
        if ($live) {Start-Sleep -Seconds 45}
    } while ($live)
} finally {$lock.Dispose()}

param(
    [Parameter(Mandatory=$true)][string]$WorkPath,
    [Parameter(Mandatory=$true)][int]$CurrentReconstruction,
    [Parameter(Mandatory=$true)][int]$CurrentRenderer
)
$ErrorActionPreference = 'Stop'
$workRoot = (Resolve-Path -LiteralPath $WorkPath).Path
$renderer = Get-Process -Id $CurrentRenderer -ErrorAction SilentlyContinue
$producer = Get-Process -Id $CurrentReconstruction -ErrorAction SilentlyContinue
if ($producer) {$producer.WaitForExit()}
$python = Join-Path $workRoot 'reconstruction-env/Scripts/python.exe'
$cast = Join-Path $workRoot 'actor-drafts/cast'
# The main batch can pass a character before its generated reference arrives.
# Only rerun reconstruction when there is a completed cutout without a mesh.
$lastChange = [datetime]::UtcNow
do {
    $pending = @(Get-ChildItem -LiteralPath $cast -Directory | Where-Object {
        (Test-Path (Join-Path $_.FullName 'concept-candidate.png')) -and
        (Test-Path (Join-Path $_.FullName 'mask-draft.png')) -and
        -not (Test-Path (Join-Path $_.FullName 'mesh.glb'))
    })
    if ($pending.Count) {
        & $python (Join-Path $workRoot 'triposr-cpu/bestiary.py') --group cast --draft-masks
        if ($LASTEXITCODE) {throw 'Late cast reconstruction failed'}
        $lastChange=[datetime]::UtcNow
    } else {Start-Sleep -Seconds 30}
} while (((Get-ChildItem -LiteralPath $cast -Recurse -Filter concept-candidate.png).Count -lt 44) -and
         (([datetime]::UtcNow-$lastChange).TotalMinutes -lt 15) -or $pending.Count)
if ($renderer) {$renderer.WaitForExit()}
& $python (Join-Path $workRoot 'render-ready-actors.py') 0
exit $LASTEXITCODE

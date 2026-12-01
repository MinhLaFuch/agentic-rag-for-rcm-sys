[CmdletBinding()]
param(
    [Parameter(Mandatory)][ValidateSet('Preflight','Fixture','Scale','Scale5k','Scale10k','FullCatalog','Validate')][string]$Stage,
    [Parameter(Mandatory)][string]$Python,
    [Parameter(Mandatory)][string]$Model,
    [Parameter(Mandatory)][string]$Checkout,
    [string]$Contract = 'experiments/paper_baselines/toys_pilot',
    [string]$RunRoot = 'experiments/paper_baselines/toys_pilot/itemrag-fit/gpu',
    [ValidateRange(1,128)][int]$BatchSize = 32,
    [ValidateRange(1,128)][int]$BlockRows = 64,
    [string]$Summaries,
    [switch]$ConfirmFullCatalog
)
$ErrorActionPreference = 'Stop'
if ($Stage -eq 'FullCatalog' -and -not $ConfirmFullCatalog) {
    throw 'FullCatalog requires an explicit -ConfirmFullCatalog switch.'
}
$Python = (Resolve-Path -LiteralPath $Python).Path
$Model = (Resolve-Path -LiteralPath $Model).Path
$Checkout = (Resolve-Path -LiteralPath $Checkout).Path
if ($Summaries) { $Summaries = (Resolve-Path -LiteralPath $Summaries).Path }
$src = (Resolve-Path -LiteralPath (Join-Path $PSScriptRoot '../..')).Path
Push-Location $src
try {
    $arguments = @('-m', 'benchmarks.paper_baselines.itemrag_pipeline', $Stage,
        '--contract', $Contract, '--model', $Model, '--checkout', $Checkout, '--run-root', $RunRoot,
        '--batch-size', "$BatchSize", '--block-rows', "$BlockRows")
    if ($Summaries) { $arguments += @('--summaries', $Summaries) }
    if ($ConfirmFullCatalog) { $arguments += '--confirm-full-catalog' }
    & $Python @arguments
    if ($LASTEXITCODE -ne 0) { throw "Python exited $LASTEXITCODE." }
} finally {
    Pop-Location
}

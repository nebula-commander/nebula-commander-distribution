# Build the Nebula Commander MSIs. Run from installer/windows/.
# Requires WiX 5 and the exes in redist/:
#   service MSI: ncclient.exe, ncclient-service.exe   (from nebula-commander-service)
#   app MSI:     NebulaCommanderApp.exe               (from nebula-commander-app-windows)
#   combined (transition release only, Product.wxs): all three
# Usage: .\build-msi.ps1 -Target service|app|combined [-Version "0.1.12"]
# Each MSI carries its own component's version; they are versioned independently.

param(
    [Parameter(Mandatory = $true)][ValidateSet("service", "app", "combined")][string]$Target,
    [string]$Version = "0.0.0",
    # Service MSI: the control API it serves (ncclient.core.service_api API_VERSION / MIN_APP_API_VERSION).
    [string]$ApiVersion = "2",
    [string]$MinAppApiVersion = "1",
    # App MSI: the API it was written for and the oldest service API it needs (app-compat.json).
    [string]$AppApiVersion = "2",
    [string]$RequiresServiceApi = "2"
)

$ErrorActionPreference = "Stop"
$ScriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $ScriptDir

$plan = @{
    service  = @{ Source = "Service.wxs"; Out = "NebulaCommanderService-windows-amd64.msi"; Exes = @("ncclient.exe", "ncclient-service.exe") }
    app      = @{ Source = "App.wxs"; Out = "NebulaCommanderApp-windows-amd64.msi"; Exes = @("NebulaCommanderApp.exe") }
    combined = @{ Source = "Product.wxs"; Out = "NebulaCommander-windows-amd64.msi"; Exes = @("ncclient.exe", "ncclient-service.exe", "NebulaCommanderApp.exe") }
}[$Target]

$redist = Join-Path $ScriptDir "redist"
foreach ($exe in $plan.Exes) {
    if (-not (Test-Path (Join-Path $redist $exe))) {
        Write-Error "Missing redist\$exe (see the header of this script for where each exe comes from)"
    }
}

& wix build $plan.Source -ext WixToolset.Util.wixext -ext WixToolset.UI.wixext -o $plan.Out -d "Version=$Version" -d "ApiVersion=$ApiVersion" -d "MinAppApiVersion=$MinAppApiVersion" -d "AppApiVersion=$AppApiVersion" -d "RequiresServiceApi=$RequiresServiceApi" -arch x64
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
Write-Host "Built $($plan.Out)"

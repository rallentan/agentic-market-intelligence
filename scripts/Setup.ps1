#requires -Version 5.1
#requires -PSEdition Desktop
param([switch]$InitializeOwner)
$ErrorActionPreference='Stop'
$root=Split-Path $PSScriptRoot
foreach ($tool in 'uv','node','tar') {Get-Command $tool -ErrorAction Stop | Out-Null}
$nodeVersion=[version]((node --version).TrimStart('v'))
if ($LASTEXITCODE -or !(($nodeVersion.Major -eq 20 -and $nodeVersion -ge [version]'20.19.0') -or $nodeVersion -ge [version]'22.12.0')) {
    throw 'Install Node 20.19 or newer in the 20.x series, or Node 22.12 or later.'
}
$chrome = @($env:ProgramFiles,${env:ProgramFiles(x86)},$env:LOCALAPPDATA) | Where-Object {
    $_ -and (Test-Path -LiteralPath (Join-Path $_ 'Google\Chrome\Application\chrome.exe') -PathType Leaf)
}
if (!$chrome) { throw 'Install Google Chrome for the dashboard and browser verification.' }
uv sync --directory "$root/backend" --locked
if ($LASTEXITCODE) {throw 'Python setup failed'}
& "$PSScriptRoot/Npm.ps1" ci --ignore-scripts --no-audit --no-fund
& "$PSScriptRoot/Npm.ps1" run build
& "$root/frontend/node_modules/@embedded-postgres/windows-x64/native/bin/postgres.exe" --version
if ($LASTEXITCODE) {throw 'PostgreSQL unavailable'}
if ($InitializeOwner) {& "$PSScriptRoot/Owner.ps1" init}
else {Write-Host 'For first use run ./scripts/Owner.ps1 init in an interactive terminal.'}

#requires -Version 5.1
param([ValidateSet('Fixture')][string]$Profile='Fixture',[switch]$WebOnly)
$ErrorActionPreference='Stop'
if ($WebOnly) { & "$PSScriptRoot/Owner.ps1" web }
else { & "$PSScriptRoot/Owner.ps1" start }

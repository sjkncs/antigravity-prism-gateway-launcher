param([Parameter(Mandatory)][string]$PrismLauncher)
$ErrorActionPreference = 'Stop'
$launcher = Get-Item -LiteralPath $PrismLauncher
if ($launcher.Extension -ne '.ps1') { throw 'Supply the installed Prism PowerShell launcher.' }
& $launcher.FullName
& (Join-Path $PSScriptRoot 'Test-Gateway.ps1')

[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$Root = Split-Path -Parent $PSScriptRoot
$Desktop = [Environment]::GetFolderPath('Desktop')

# One-click Desktop launchers. The Enable launcher only opens the CLI menu;
# Start/Stop run the guarded explicit start/pause scripts; Reauthenticate
# opens the visible Facebook login flow.
$Launchers = @(
    @{ Name = 'Enable Badminton Booking.cmd'; Target = Join-Path $Root 'Manage Badminton Booking.cmd' },
    @{ Name = 'Start Badminton Booking.cmd'; Target = Join-Path $Root 'Start Badminton Booking.cmd' },
    @{ Name = 'Stop Badminton Booking.cmd'; Target = Join-Path $Root 'Stop Badminton Booking.cmd' },
    @{ Name = 'Reauthenticate Facebook.cmd'; Target = Join-Path $Root 'Reauthenticate Facebook.cmd' }
)
foreach ($Launcher in $Launchers) {
    if (!(Test-Path -LiteralPath $Launcher.Target)) { throw "Missing launcher target: $($Launcher.Target)" }
    $lines = @(
        '@echo off'
        'setlocal'
        "call ""$($Launcher.Target)"""
        'set "RC=%ERRORLEVEL%"'
        'exit /b %RC%'
    )
    Set-Content -LiteralPath (Join-Path $Desktop $Launcher.Name) -Value $lines -Encoding ASCII
}
Write-Host 'Desktop booking launchers updated: Enable (menu), Start, Stop, Reauthenticate Facebook.'

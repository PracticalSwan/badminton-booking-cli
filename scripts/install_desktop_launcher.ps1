[CmdletBinding()]
param()

$ErrorActionPreference = 'Stop'
Set-StrictMode -Version Latest
$Root = Split-Path -Parent $PSScriptRoot
$Desktop = [Environment]::GetFolderPath('Desktop')

# The Desktop gets exactly ONE launcher: the CLI menu. Starting, pausing and
# Facebook re-login stay inside that menu and in the project folder.
$Target = Join-Path $Desktop 'Enable Badminton Booking.cmd'
$Manager = Join-Path $Root 'Manage Badminton Booking.cmd'
if (!(Test-Path -LiteralPath $Manager)) { throw "Missing manager launcher: $Manager" }
$lines = @(
    '@echo off'
    'setlocal'
    'title Badminton Booking CLI'
    "call ""$Manager"""
    'set "RC=%ERRORLEVEL%"'
    'exit /b %RC%'
)
Set-Content -LiteralPath $Target -Value $lines -Encoding ASCII
Write-Host 'Desktop booking menu launcher updated.'

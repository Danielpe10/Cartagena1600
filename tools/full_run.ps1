# Cartagena 1600: a full live run that can be left alone.
#
#   .\tools\full_run.ps1                       # xAI, cast of 8, 100 turns, at most 10 USD (ruling A27)
#   .\tools\full_run.ps1 -Turns 200 -Budget 25
#   .\tools\full_run.ps1 -Provider offline     # no model, no cost: a dry run of the same thing
#
# It opens the server in a second window (tools\live_run.ps1) and keeps the run moving from this one,
# whether or not the browser tab is on screen. When this window says END, wait for "Partida guardada" in the
# server's window, then close both. To stop early: Ctrl+C once in the SERVER's window, and wait for the same words.
param(
    [int]$Turns = 100,
    [double]$Budget = 10,
    [string]$Provider = "xai",
    [int]$Seed = 1700,
    [int]$Port = 5000
)
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) {
    Write-Host "Port $Port is in use: an earlier run's server is still up. Press Ctrl+C once in its window, wait for 'Partida guardada', then run this again." -ForegroundColor Red
    exit 1
}

$cmd = "& '$root\tools\live_run.ps1' -Provider $Provider -Turns $Turns -Budget $Budget -Seed $Seed -Port $Port"
Start-Process powershell -ArgumentList "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", $cmd | Out-Null

Write-Host "Waiting for the server on port $Port ..." -ForegroundColor Cyan
$up = $false
foreach ($i in 1..60) {
    Start-Sleep -Seconds 3
    if (Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue) { $up = $true; break }
}
if (-not $up) {
    Write-Host "The server did not come up in three minutes. Read its window for the reason." -ForegroundColor Red
    exit 1
}
Write-Host "Server up. Driving the run to turn $Turns; one line per turn. The computer will not sleep while this runs (do not close the lid)." -ForegroundColor Cyan
$env:PYTHONUTF8 = "1"
# The interpreter: C16_PYTHON when set, else the project's .venv, else python on the PATH (requirements.txt).
$py = if ($env:C16_PYTHON) { $env:C16_PYTHON } elseif (Test-Path .venv\Scripts\python.exe) { ".venv\Scripts\python.exe" } else { "python" }
& $py "$PSScriptRoot\full_run_drive.py" $Port

# Cartagena 1600: a live watched run with a model-driven cast.  Usage, from anywhere:
#
#   cd <the project folder>
#   .\tools\live_run.ps1                          # xAI, cast of 8, 40 turns, at most 5 USD
#   .\tools\live_run.ps1 -Turns 80 -Budget 8
#   .\tools\live_run.ps1 -Provider local          # the model served on this machine: no cost
#   .\tools\live_run.ps1 -Provider offline        # rule-written lines: no cost, no key
#
# The key is read from .env in the project folder (XAI_API_KEY=...), never from this file.
# Stop with Ctrl+C once and wait for "Partida guardada". The cost is in logs\runs\<run>\summary.md.
param(
    [string]$Provider = "xai",
    [int]$Turns = 40,
    [double]$Budget = 5,
    [string]$Start = "1586",
    [int]$Seed = 1700,
    [int]$Port = 5000,
    # Seconds a turn stays on screen. With a cast of eight a round of answers takes about 20 s: at the page's
    # own 12 s the brain missed 13 of 40 turns (run of 2026-12-07, 16:08).
    [double]$Speed = 25,
    # Seven houses and the Governor (Daniel, 2026-12-07, ruling A20): three rival clothiers and the
    # weaver who supplies them, a sugar estate, the sawmill of the rebuilding, the town's baker.
    [string]$Cast = "Casa Aguirre,Compañía de Algodón,Obraje de Getsemaní,Taller Moreau,Cañaveral de Ríos,Aserradero del Río,Panadería La Hogaza,El Gobernador",
    [string]$Model = ""
)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)

if ($Provider -eq "xai" -and -not $env:XAI_API_KEY) {
    if (-not (Test-Path .env) -or -not (Select-String -Path .env -Pattern '^XAI_API_KEY=.+' -Quiet)) {
        Write-Host "No XAI_API_KEY in .env: add a line XAI_API_KEY=... to the .env file in this folder." -ForegroundColor Red
        exit 1
    }
}
$busy = Get-NetTCPConnection -LocalPort $Port -State Listen -ErrorAction SilentlyContinue
if ($busy) {
    Write-Host "Port $Port is in use (another game server?). Stop it first, or add -Port 5002." -ForegroundColor Red
    exit 1
}

$env:CEREBRO_PROVIDER   = $Provider
$env:CEREBRO_CAST       = $Cast
$env:CEREBRO_BUDGET_USD = "$Budget"
if ($Model) { $env:CEREBRO_MODEL = $Model } else { Remove-Item Env:CEREBRO_MODEL -ErrorAction SilentlyContinue }
$env:PYTHONUTF8 = "1"

$n = ($Cast -split ",").Count
Write-Host "Live run: provider $Provider, cast of $n, $Turns turns, start $Start, seed $Seed, at most $Budget USD." -ForegroundColor Cyan
Write-Host "Watch at http://127.0.0.1:$Port/spectate?speed=$Speed  -  stop with Ctrl+C once and wait for 'Partida guardada'." -ForegroundColor Cyan
# The interpreter: C16_PYTHON when set, else the project's .venv, else python on the PATH (requirements.txt).
$py = if ($env:C16_PYTHON) { $env:C16_PYTHON } elseif (Test-Path .venv\Scripts\python.exe) { ".venv\Scripts\python.exe" } else { "python" }
& $py play_server.py --spectate --start $Start --turns $Turns --seed $Seed --port $Port --speed $Speed

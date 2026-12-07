# Arranque en 1 paso para el profesor / compañeros (Windows)
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

Write-Host ""
Write-Host "=== Gastrobar Entrega 2 ===" -ForegroundColor Cyan

if (-not (Test-Path .env)) {
    Copy-Item .env.example .env
    Write-Host "[ok] Se creo .env desde .env.example (GROQ_API_KEY opcional)." -ForegroundColor Green
}

Write-Host "[..] Levantando Docker (primera vez puede tardar por la imagen/modelos)..." -ForegroundColor Yellow
docker compose up -d --build
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Docker Compose fallo. Abre Docker Desktop y vuelve a intentar." -ForegroundColor Red
    exit 1
}

Write-Host "[..] Esperando Jupyter..." -ForegroundColor Yellow
$ok = $false
for ($i = 0; $i -lt 60; $i++) {
    try {
        $r = Invoke-WebRequest -Uri "http://localhost:8890/lab" -UseBasicParsing -TimeoutSec 2 -ErrorAction SilentlyContinue
        if ($r.StatusCode -ge 200) { $ok = $true; break }
    } catch { }
    Start-Sleep -Seconds 2
}

$url = "http://localhost:8890/lab?token=bd-relacionales"
Write-Host ""
Write-Host "Listo." -ForegroundColor Green
Write-Host "Abre: $url"
Write-Host "Notebook: notebooks/00_entrega2_pipeline.ipynb  ->  Run All"
Write-Host ""
Write-Host "Demo automatica (sin Jupyter):  .\demo.ps1" -ForegroundColor Cyan
Write-Host ""

try { Start-Process $url } catch { }

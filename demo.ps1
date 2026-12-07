# Corre seed + ingest + consultas + evaluacion dentro del contenedor
$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

$running = docker ps --filter "name=gastrobar_e2_jupyter" --format "{{.Names}}"
if (-not $running) {
    Write-Host "Jupyter no esta arriba. Ejecuta primero: .\start.ps1" -ForegroundColor Red
    exit 1
}

Write-Host "Ejecutando pipeline completo (puede tardar varios minutos)..." -ForegroundColor Yellow
docker exec -e PYTHONPATH=/home/estudiante/trabajo -w /home/estudiante/trabajo gastrobar_e2_jupyter python -m app.run_all
if ($LASTEXITCODE -ne 0) {
    Write-Host "Pipeline termino con error." -ForegroundColor Red
    exit 1
}
Write-Host ""
Write-Host "Listo. Resultados en carpeta outputs/" -ForegroundColor Green

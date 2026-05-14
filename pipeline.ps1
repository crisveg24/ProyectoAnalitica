# Pipeline completo: extraccion -> limpieza -> BD -> dashboard
# Ejecutar desde la raiz del proyecto: .\pipeline.ps1

$ErrorActionPreference = "Stop"
$env:PYTHONIOENCODING = "utf-8"

Write-Host "=== PIPELINE DE ANALITICA DE FACTURAS ===" -ForegroundColor Cyan

# Activar entorno virtual
if (Test-Path ".\venv\Scripts\Activate.ps1") {
    & ".\venv\Scripts\Activate.ps1"
}
else {
    Write-Host "Creando entorno virtual..." -ForegroundColor Yellow
    python -m venv venv
    & ".\venv\Scripts\Activate.ps1"
    pip install -q -r requirements.txt
}

# Verificar API key
$apiKey = $env:GOOGLE_API_KEY
if (-not $apiKey) {
    $apiKey = (Get-Content .env -ErrorAction SilentlyContinue | Select-String "GOOGLE_API_KEY" | ForEach-Object { $_ -replace "GOOGLE_API_KEY=", "" })
}
if (-not $apiKey) {
    Write-Host "ERROR: GOOGLE_API_KEY no configurada en .env" -ForegroundColor Red
    exit 1
}
Write-Host "API key: OK" -ForegroundColor Green

# Paso 1
Write-Host "`n[1/3] Extrayendo datos de facturas con Gemini..." -ForegroundColor Yellow
python src/extraccion.py
if ($LASTEXITCODE -ne 0) { Write-Host "Fallo extraccion" -ForegroundColor Red; exit 1 }

# Paso 2
Write-Host "`n[2/3] Limpiando y normalizando datos..." -ForegroundColor Yellow
python src/limpieza.py
if ($LASTEXITCODE -ne 0) { Write-Host "Fallo limpieza" -ForegroundColor Red; exit 1 }

# Paso 3
Write-Host "`n[3/3] Cargando en base de datos SQLite..." -ForegroundColor Yellow
python src/almacenamiento.py
if ($LASTEXITCODE -ne 0) { Write-Host "Fallo almacenamiento" -ForegroundColor Red; exit 1 }

Write-Host "`n=== PIPELINE COMPLETADO ===" -ForegroundColor Green
Write-Host "Para ver el dashboard ejecuta:" -ForegroundColor Cyan
Write-Host "  streamlit run src/dashboard.py" -ForegroundColor White

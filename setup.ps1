# Configurar Proyecto de Analítica de Facturas

# Verificar Python
Write-Host "`nVerificando Python..." -ForegroundColor Yellow
python --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "ERROR: Python no está instalado o no está en PATH" -ForegroundColor Red
    exit 1
}

# Crear entorno virtual
Write-Host "`nCreando entorno virtual..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "OK: Entorno virtual creado" -ForegroundColor Green
}
else {
    Write-Host "OK: Entorno virtual ya existe" -ForegroundColor Green
}

# Activar entorno virtual
Write-Host "`nActivando entorno virtual..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Instalar dependencias
Write-Host "`nInstalando dependencias..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet
Write-Host "OK: Dependencias instaladas" -ForegroundColor Green

# Verificar API key
Write-Host "`nVerificando API key..." -ForegroundColor Yellow
$apiKey = [System.Environment]::GetEnvironmentVariable("GOOGLE_API_KEY", "User")

if ($apiKey) {
    Write-Host "OK: GOOGLE_API_KEY configurada" -ForegroundColor Green
}
else {
    Write-Host "ERROR: GOOGLE_API_KEY no configurada" -ForegroundColor Red
    exit 1
}

Write-Host "`n✅ Setup completado!" -ForegroundColor Green

Write-Host "🚀 Configurando Proyecto de Analítica de Facturas..." -ForegroundColor Cyan

# Verificar Python
Write-Host "`n1. Verificando Python..." -ForegroundColor Yellow
python --version
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Python no está instalado o no está en PATH" -ForegroundColor Red
    exit 1
}

# Crear entorno virtual
Write-Host "`n2. Creando entorno virtual..." -ForegroundColor Yellow
if (-not (Test-Path "venv")) {
    python -m venv venv
    Write-Host "✓ Entorno virtual creado" -ForegroundColor Green
} else {
    Write-Host "✓ Entorno virtual ya existe" -ForegroundColor Green
}

# Activar entorno virtual
Write-Host "`n3. Activando entorno virtual..." -ForegroundColor Yellow
& ".\venv\Scripts\Activate.ps1"

# Instalar dependencias
Write-Host "`n4. Instalando dependencias..." -ForegroundColor Yellow
pip install -r requirements.txt --quiet
Write-Host "✓ Dependencias instaladas" -ForegroundColor Green

# Verificar API key
Write-Host "`n5. Verificando API key..." -ForegroundColor Yellow
$apiKey = [System.Environment]::GetEnvironmentVariable("GOOGLE_API_KEY", "User")

if ($apiKey) {
    Write-Host "✓ GOOGLE_API_KEY configurada en variables de entorno" -ForegroundColor Green
    Write-Host "   (Clave enmascarada por seguridad)" -ForegroundColor Gray
} else {
    Write-Host "❌ GOOGLE_API_KEY no configurada" -ForegroundColor Red
    Write-Host "   Configúrala ejecutando en PowerShell:" -ForegroundColor Yellow
    Write-Host '   [System.Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "tu_clave_aqui", "User")' -ForegroundColor Cyan
    exit 1
}

Write-Host "`n✅ Configuración completada!" -ForegroundColor Green
Write-Host "`nPróximos pasos:" -ForegroundColor Cyan
Write-Host "1. Ejecuta: python extraccion_facturas_gemini.py" -ForegroundColor White
Write-Host "2. Ejecuta: python limpiar_facturas.py" -ForegroundColor White
Write-Host "3. Ejecuta: python almacenar_facturas.py" -ForegroundColor White
Write-Host "4. Ejecuta: streamlit run dashboard.py" -ForegroundColor White

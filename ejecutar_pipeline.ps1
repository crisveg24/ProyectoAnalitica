Write-Host "╔════════════════════════════════════════════╗" -ForegroundColor Cyan
Write-Host "║  PIPELINE: Analítica de Facturas con IA   ║" -ForegroundColor Cyan
Write-Host "╚════════════════════════════════════════════╝" -ForegroundColor Cyan

# Verificar API key
$apiKey = [System.Environment]::GetEnvironmentVariable("GOOGLE_API_KEY", "User")
if (-not $apiKey) {
    Write-Host "`n❌ ERROR: GOOGLE_API_KEY no configurada" -ForegroundColor Red
    Write-Host "Configúrala ejecutando:" -ForegroundColor Yellow
    Write-Host '[System.Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "tu_clave", "User")' -ForegroundColor Cyan
    exit 1
}

Write-Host "`n✓ API key configurada`n" -ForegroundColor Green

# Paso 1: Extracción
Write-Host "─── PASO 1: Extracción de Facturas con IA ───" -ForegroundColor Yellow
python extraccion_facturas_gemini.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error en extracción" -ForegroundColor Red
    exit 1
}

# Paso 2: Limpieza
Write-Host "`n─── PASO 2: Limpieza de Datos ───" -ForegroundColor Yellow
python limpiar_facturas.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error en limpieza" -ForegroundColor Red
    exit 1
}

# Paso 3: Almacenamiento
Write-Host "`n─── PASO 3: Almacenamiento en BD ───" -ForegroundColor Yellow
python almacenar_facturas.py
if ($LASTEXITCODE -ne 0) {
    Write-Host "❌ Error en almacenamiento" -ForegroundColor Red
    exit 1
}

# Resumen
Write-Host "`n╔════════════════════════════════════════════╗" -ForegroundColor Green
Write-Host "║  ✅ PIPELINE COMPLETADO EXITOSAMENTE      ║" -ForegroundColor Green
Write-Host "╚════════════════════════════════════════════╝" -ForegroundColor Green

Write-Host "`n📊 ARCHIVOS GENERADOS:" -ForegroundColor Cyan
Write-Host "  ├─ facturas_extraidas.csv (datos crudos)" -ForegroundColor White
Write-Host "  ├─ facturas_limpias.csv (datos procesados)" -ForegroundColor White
Write-Host "  └─ facturas.db (base de datos SQLite)" -ForegroundColor White

Write-Host "`n🚀 SIGUIENTE PASO:" -ForegroundColor Cyan
Write-Host "  Ejecuta: streamlit run dashboard.py" -ForegroundColor Yellow
Write-Host "  Abrirá: http://localhost:8501" -ForegroundColor Yellow

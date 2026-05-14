# 📊 Proyecto Integrado de Analítica de Facturas con IA

Sistema completo para procesar automáticamente facturas, extraer información clave con IA (Google Gemini), estructurar datos y visualizar análisis en un dashboard interactivo.

---

## 🎯 Características

✅ **Extracción inteligente** con Google Gemini API (gratuito)  
✅ **Limpieza automática** de datos inconsistentes  
✅ **Almacenamiento** en base de datos SQLite  
✅ **Dashboard interactivo** con Streamlit  
✅ **Análisis ejecutivo** de gastos y tendencias  

---

## 🚀 Configuración Inicial

### 1. Obtener API Key de Google Gemini

1. Ve a: https://makersuite.google.com/app/apikey
2. Crea una API key (es gratis)
3. La clave se configura automáticamente como variable de entorno

### 2. Ejecutar Setup

```powershell
.\setup.ps1
```

Esto:
- Crea entorno virtual
- Instala dependencias
- Verifica que la API key esté configurada

---

## 📋 Pasos del Flujo de Trabajo

### Paso 1: Extracción de Datos
```bash
python extraccion_facturas_gemini.py
```
- Lee PDFs de facturas
- Extrae: fecha, proveedor, concepto, valor, impuestos, categoría, moneda
- Guarda en `facturas_extraidas.csv`

### Paso 2: Limpieza de Datos
```bash
python limpiar_facturas.py
```
- Valida datos extraídos
- Corrige formatos de números y fechas
- Elimina registros incompletos
- Guarda en `facturas_limpias.csv`

### Paso 3: Almacenamiento en BD
```bash
python almacenar_facturas.py
```
- Crea tabla en SQLite
- Inserta datos limpios
- Genera `facturas.db`

### Paso 4: Visualización en Dashboard
```bash
streamlit run dashboard.py
```
- Abre dashboard interactivo en `http://localhost:8501`
- Gráficos por proveedor, categoría, fechas
- Análisis ejecutivo con hallazgos

---

## 📁 Estructura del Proyecto

```
├── extraccion_facturas_gemini.py    # ⭐ Extrae datos con IA
├── limpiar_facturas.py              # Limpia datos
├── almacenar_facturas.py            # Almacena en BD
├── dashboard.py                     # Dashboard con Streamlit
├── requirements.txt                 # Dependencias
├── .env.example                     # Template de variables
├── .gitignore                       # Ignora archivos sensibles
├── facturas_extraidas.csv           # Datos crudos
├── facturas_limpias.csv             # Datos procesados
├── facturas.db                      # Base de datos SQLite
└── Facturas/                        # Carpeta con PDFs de entrada
```

---

## 🔒 Seguridad

- API key se configura como **variable de entorno** (no en código)
- `.gitignore` previene que se suba información sensible
- Usa `.env.example` como plantilla

---

## 📊 Resultados Esperados

**Dashboard muestra:**
- Total de gastos
- Total de impuestos
- Número de facturas procesadas
- Gráficos por proveedor y categoría
- Tendencias en el tiempo
- Análisis ejecutivo

---

## 📝 Nota sobre Datos

- Las facturas deben estar en formato PDF
- Se extraen automáticamente: fecha, proveedor, valor, impuestos, categoría
- Los datos se anoniman en el almacenamiento
- No se almacenan datos sensibles sin procesar

---

## 🛠️ Solución de Problemas

### "GOOGLE_API_KEY no configurada"
```powershell
[System.Environment]::SetEnvironmentVariable("GOOGLE_API_KEY", "tu_clave", "User")
```

### "Módulo no encontrado"
```bash
pip install -r requirements.txt
```

### "Facturas/ directorio no encontrado"
Asegúrate de que la carpeta con PDFs tenga el mismo nombre en `extraccion_facturas_gemini.py`

---

## ✨ Tecnologías Utilizadas

- **Python 3.8+**
- **Google Gemini API** (Extracción IA)
- **Pandas** (Limpieza de datos)
- **SQLite** (Base de datos)
- **Streamlit** (Dashboard)
- **Plotly** (Gráficos interactivos)

---

## 📄 Autor

Proyecto académico de Analítica de Datos

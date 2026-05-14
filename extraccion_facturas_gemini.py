import os
import json
import csv
import base64
from pathlib import Path
import google.generativeai as genai

# Configurar API key desde variable de entorno
api_key = os.getenv('GOOGLE_API_KEY')
if not api_key:
    raise ValueError("❌ ERROR: Variable de entorno GOOGLE_API_KEY no configurada")

genai.configure(api_key=api_key)

# Buscar carpeta de facturas automáticamente
import glob
facturas_dirs = glob.glob('*Facturas*')
if facturas_dirs:
    # Buscar subcarpeta con PDFs
    for d in facturas_dirs:
        subdir = Path(d)
        if list(subdir.glob('*.pdf')):
            FACTURAS_DIR = str(subdir)
            break
        # Si hay subcarpeta dentro
        subdirs = list(subdir.glob('*/'))
        if subdirs and list(subdirs[0].glob('*.pdf')):
            FACTURAS_DIR = str(subdirs[0])
            break
else:
    FACTURAS_DIR = 'Facturas para proyectode analítica'
CAMPOS = ['archivo', 'fecha', 'proveedor', 'concepto', 'valor', 'impuestos', 'categoria', 'moneda']

PROMPT = """Analiza esta factura/invoice y extrae los datos en formato JSON.
Devuelve SOLO el JSON válido sin bloques de código ni explicaciones adicionales.

Busca e identifica:
- fecha: Fecha del documento (formato YYYY-MM-DD)
- proveedor: Nombre de la empresa/tienda emisora
- concepto: Descripción del producto o servicio principal
- valor: Total de la factura (solo número)
- impuestos: Monto de impuestos/IVA (solo número)
- categoria: Una de estas: Muebles/Tecnología/Papelería/Servicios/Transporte/Alimentos/Otro
- moneda: Tipo de moneda (USD/COP/EUR/MXN/etc)

Si no encuentras un campo, usa null. Asegúrate de que el JSON sea válido.

Ejemplo de respuesta:
{"fecha": "2023-01-15", "proveedor": "Empresa ABC", "concepto": "Servicios", "valor": 500.00, "impuestos": 50.00, "categoria": "Servicios", "moneda": "USD"}
"""

resultados = []
facturas_dir = Path(FACTURAS_DIR)

if not facturas_dir.exists():
    print(f"❌ ERROR: Directorio {FACTURAS_DIR} no encontrado")
    exit(1)

archivos_pdf = list(facturas_dir.glob('*.pdf'))
total = len(archivos_pdf)
print(f"📄 {total} facturas encontradas\n")

for idx, ruta_pdf in enumerate(archivos_pdf, 1):
    archivo = ruta_pdf.name
    print(f"[{idx}/{total}] Procesando: {archivo}...", end=" ")

    try:
        # Leer y codificar PDF
        with open(ruta_pdf, 'rb') as f:
            pdf_data = base64.standard_b64encode(f.read()).decode()

        # Enviar a Gemini
        model = genai.GenerativeModel('gemini-1.5-flash')
        response = model.generate_content([
            {"mime_type": "application/pdf", "data": pdf_data},
            PROMPT
        ])

        # Parsear respuesta
        texto_respuesta = response.text.strip()
        # Limpiar si tiene bloques de código
        texto_respuesta = texto_respuesta.replace('```json', '').replace('```', '').strip()

        datos = json.loads(texto_respuesta)
        datos['archivo'] = archivo
        resultados.append(datos)

        valor = datos.get('valor', 'N/A')
        moneda = datos.get('moneda', '')
        print(f"✓ ${valor} {moneda}")

    except json.JSONDecodeError as e:
        print(f"✗ Error JSON: {e}")
        resultados.append({c: None for c in CAMPOS} | {'archivo': archivo})
    except Exception as e:
        print(f"✗ Error: {str(e)[:50]}")
        resultados.append({c: None for c in CAMPOS} | {'archivo': archivo})

# Guardar resultados en CSV
with open('facturas_extraidas.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=CAMPOS)
    writer.writeheader()
    for row in resultados:
        writer.writerow({c: row.get(c, '') for c in CAMPOS})

exitosas = sum(1 for r in resultados if r.get('valor'))
print(f'\n✅ {exitosas}/{total} facturas extraídas correctamente')
print(f'📊 Datos guardados en: facturas_extraidas.csv')

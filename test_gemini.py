import os, json, csv, base64, glob
from pathlib import Path

# Cargar .env si existe
try:
    from dotenv import load_dotenv
    load_dotenv()
except:
    pass

import google.generativeai as genai

api_key = os.getenv('GOOGLE_API_KEY') or os.getenv('GOOGLE_API_KEY')
if not api_key:
    print("ERROR: GOOGLE_API_KEY no configurada en .env o variables de entorno")
    exit(1)

genai.configure(api_key=api_key)

FACTURAS_DIR = 'Facturas/pdfs'
if not Path(FACTURAS_DIR).exists():
    FACTURAS_DIR = 'Facturas'
if not Path(FACTURAS_DIR).exists():
    print(f"ERROR: Carpeta de facturas no encontrada")
    exit(1)

print(f"Carpeta: {FACTURAS_DIR}")

PROMPT = """Analiza esta factura y devuelve SOLO un JSON sin bloques de codigo:
{
  "fecha": "YYYY-MM-DD o null",
  "proveedor": "nombre del emisor/tienda o null",
  "concepto": "producto o servicio principal",
  "valor": numero total como float o null,
  "impuestos": numero de impuestos como float o null,
  "categoria": "Muebles/Tecnologia/Papeleria/Servicios/Transporte/Alimentos/Otro",
  "moneda": "USD/COP/EUR/etc."
}"""

facturas_dir = Path(FACTURAS_DIR)
archivos = list(facturas_dir.glob('*.pdf'))[:3]
print(f"\nProcesando {len(archivos)} facturas de prueba...\n")

for idx, ruta in enumerate(archivos, 1):
    archivo = ruta.name
    print(f"[{idx}] {archivo}...", end=" ", flush=True)
    try:
        with open(ruta, 'rb') as f:
            pdf_data = base64.standard_b64encode(f.read()).decode()

        model = genai.GenerativeModel('gemini-pro-vision')
        response = model.generate_content([
            {'mime_type': 'application/pdf', 'data': pdf_data},
            PROMPT
        ])

        text = response.text.strip().replace('```json', '').replace('```', '').strip()
        datos = json.loads(text)
        valor = datos.get('valor', 'N/A')
        moneda = datos.get('moneda', '')
        print(f"OK - ${valor} {moneda}")

    except Exception as e:
        print(f"ERROR: {str(e)[:50]}")

print("\n✓ Test completado exitosamente")

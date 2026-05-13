import os, base64, json, csv
import anthropic

FACTURAS_DIR = 'Facturas'
CAMPOS = ['archivo','fecha','proveedor','concepto','valor','impuestos','categoria','moneda']

client = anthropic.Anthropic()  # Toma ANTHROPIC_API_KEY del entorno

PROMPT = """Analiza esta factura y devuelve SOLO un JSON sin bloques de código:
{
  "fecha": "YYYY-MM-DD o null",
  "proveedor": "nombre del emisor/tienda o null",
  "concepto": "producto o servicio principal",
  "valor": número total como float o null,
  "impuestos": número de impuestos como float o null,
  "categoria": "Muebles/Tecnología/Papelería/Servicios/Transporte/Alimentos/Otro",
  "moneda": "USD/COP/EUR/etc."
}"""

resultados = []

for archivo in os.listdir(FACTURAS_DIR):
    ruta = os.path.join(FACTURAS_DIR, archivo)
    if not archivo.lower().endswith('.pdf'):
        continue
    print(f"Procesando: {archivo}")
    with open(ruta, 'rb') as f:
        b64 = base64.standard_b64encode(f.read()).decode()
    try:
        resp = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=512,
            messages=[{"role": "user", "content": [
                {"type": "document", "source": {"type": "base64", "media_type": "application/pdf", "data": b64}},
                {"type": "text", "text": PROMPT}
            ]}]
        )
        texto = resp.content[0].text.strip().replace('```json','').replace('```','')
        datos = json.loads(texto)
        datos['archivo'] = archivo
        resultados.append(datos)
        print(f"  ✓ total: {datos.get('valor')} {datos.get('moneda','')}")
    except Exception as e:
        print(f"  ✗ Error: {e}")
        resultados.append({c: '' for c in CAMPOS} | {'archivo': archivo})

with open('facturas_extraidas.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=CAMPOS)
    writer.writeheader()
    for row in resultados:
        writer.writerow({c: row.get(c, '') for c in CAMPOS})

print(f'\n✅ {len(resultados)} facturas guardadas en facturas_extraidas.csv')
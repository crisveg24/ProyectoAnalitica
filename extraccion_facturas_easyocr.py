import os, json, csv, re
from pathlib import Path
from pdf2image import convert_from_path
import easyocr
from datetime import datetime

FACTURAS_DIR = 'Facturas/pdfs'
CAMPOS = ['archivo', 'fecha', 'proveedor', 'concepto', 'valor', 'impuestos', 'categoria', 'moneda']

# Inicializar OCR (descarga modelo la primera vez)
print("Inicializando EasyOCR...")
reader = easyocr.Reader(['en', 'es'], gpu=False)

def extraer_numero(texto):
    """Extrae primer numero del texto"""
    match = re.search(r'[\d,]+\.?\d*', texto.replace(',', ''))
    return float(match.group().replace(',', '')) if match else None

def detectar_categoria(texto):
    """Detecta categoria basada en palabras clave"""
    texto_lower = texto.lower()
    if any(x in texto_lower for x in ['silla', 'mesa', 'sofa', 'mueble']):
        return 'Muebles'
    elif any(x in texto_lower for x in ['laptop', 'computadora', 'monitor', 'mouse', 'teclado', 'phone']):
        return 'Tecnología'
    elif any(x in texto_lower for x in ['papel', 'bolígrafo', 'carpeta', 'impresora']):
        return 'Papelería'
    elif any(x in texto_lower for x in ['taxi', 'uber', 'transporte', 'gasolina']):
        return 'Transporte'
    elif any(x in texto_lower for x in ['pizza', 'comida', 'café', 'almuerzo', 'restaurante']):
        return 'Alimentos'
    elif any(x in texto_lower for x in ['consultoría', 'servicio', 'asesoría', 'mantenimiento']):
        return 'Servicios'
    return 'Otro'

resultados = []
facturas_dir = Path(FACTURAS_DIR)

if not facturas_dir.exists():
    print(f"ERROR: {FACTURAS_DIR} no encontrada")
    exit(1)

archivos_pdf = list(facturas_dir.glob('*.pdf'))
total = len(archivos_pdf)
print(f"Procesando {total} facturas...\n")

for idx, ruta_pdf in enumerate(archivos_pdf, 1):
    archivo = ruta_pdf.name
    print(f"[{idx}/{total}] {archivo}...", end=" ", flush=True)

    try:
        # Convertir PDF a imagenes
        imagenes = convert_from_path(str(ruta_pdf), first_page=1, last_page=1)
        imagen = imagenes[0]

        # Extraer texto con OCR
        resultado_ocr = reader.readtext(imagen, detail=0)
        texto_completo = ' '.join(resultado_ocr)

        # Extraer informacion
        # Buscar moneda
        moneda = 'USD'
        if '$' in texto_completo or 'USD' in texto_completo:
            moneda = 'USD'
        elif '€' in texto_completo or 'EUR' in texto_completo:
            moneda = 'EUR'
        elif 'COP' in texto_completo:
            moneda = 'COP'

        # Extraer valor (último número grande)
        numeros = re.findall(r'[\d,]+\.?\d*', texto_completo)
        valor = float(numeros[-1].replace(',', '')) if numeros else None

        # Extraer fecha (formato YYYY-MM-DD, DD/MM/YYYY, etc)
        fecha_match = re.search(r'(\d{1,4}[-/]\d{1,2}[-/]\d{1,4})', texto_completo)
        fecha = None
        if fecha_match:
            try:
                fecha_str = fecha_match.group()
                # Intentar diferentes formatos
                for fmt in ['%Y-%m-%d', '%d-%m-%Y', '%m-%d-%Y', '%d/%m/%Y', '%Y/%m/%d']:
                    try:
                        fecha = datetime.strptime(fecha_str.replace('/', '-'), fmt if '-' in fmt else fmt.replace('-', '/')).strftime('%Y-%m-%d')
                        break
                    except:
                        pass
            except:
                pass

        # Extrer proveedor (primeras palabras)
        proveedor = ' '.join(resultado_ocr[:3]) if resultado_ocr else None

        # Extracto de concepto
        concepto = ' '.join(resultado_ocr[3:8]) if len(resultado_ocr) > 3 else texto_completo[:50]

        # Detectar categoria
        categoria = detectar_categoria(texto_completo)

        # Impuestos (asumir 0 si no está especificado)
        impuestos_match = re.search(r'(?:impuesto|IVA|tax|impuesto)[\s:]*(\d+[,.]?\d*)', texto_completo, re.IGNORECASE)
        impuestos = float(impuestos_match.group(1).replace(',', '.')) if impuestos_match else None

        datos = {
            'archivo': archivo,
            'fecha': fecha,
            'proveedor': proveedor,
            'concepto': concepto,
            'valor': valor,
            'impuestos': impuestos,
            'categoria': categoria,
            'moneda': moneda
        }

        resultados.append(datos)
        print(f"✓ ${valor} {moneda}")

    except Exception as e:
        print(f"ERROR: {str(e)[:40]}")
        resultados.append({c: None for c in CAMPOS} | {'archivo': archivo})

# Guardar resultados
with open('facturas_extraidas.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=CAMPOS)
    writer.writeheader()
    for row in resultados:
        writer.writerow({c: row.get(c) for c in CAMPOS})

exitosas = sum(1 for r in resultados if r.get('valor'))
print(f'\nOK: {exitosas}/{total} facturas extraidas')
print('Datos guardados en: facturas_extraidas.csv')

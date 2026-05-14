# -*- coding: utf-8 -*-
"""
Extrae datos estructurados de facturas PDF usando Google Gemini API.
Resultado: datos/facturas_extraidas.csv
"""

import os
import sys
import json
import csv
import time
from pathlib import Path

import pdfplumber
from dotenv import load_dotenv
from google import genai

# ── Configuración ────────────────────────────────────────────────
load_dotenv()

API_KEY = os.getenv("GOOGLE_API_KEY")
if not API_KEY:
    print("ERROR: Variable GOOGLE_API_KEY no encontrada en .env")
    sys.exit(1)

FACTURAS_DIR = Path("Facturas/pdfs")
SALIDA_CSV   = Path("datos/facturas_extraidas.csv")
MODELO       = "gemini-2.0-flash"   # gratis, rápido
CAMPOS       = ["archivo", "fecha", "proveedor", "concepto",
                "valor", "impuestos", "categoria", "moneda"]

PROMPT = """\
Eres un asistente que extrae datos de facturas.
Analiza el siguiente texto de una factura y devuelve ÚNICAMENTE un objeto JSON
(sin bloques de código, sin explicaciones) con estos campos:

{
  "fecha":      "YYYY-MM-DD  (fecha de emisión, null si no aparece)",
  "proveedor":  "nombre de la empresa/tienda que emite la factura",
  "concepto":   "descripción breve del producto o servicio principal",
  "valor":      número decimal con el total de la factura,
  "impuestos":  número decimal con el monto de impuestos/IVA (0 si no aparece),
  "categoria":  "una de: Muebles / Tecnología / Papelería / Servicios / Transporte / Alimentos / Otro",
  "moneda":     "código ISO: USD / COP / EUR / MXN / etc."
}

Usa null para campos que no puedas determinar con certeza.

TEXTO DE LA FACTURA:
"""

# ── Funciones ─────────────────────────────────────────────────────

def extraer_texto_pdf(ruta: Path) -> str:
    """Extrae todo el texto de un PDF con pdfplumber."""
    texto = []
    with pdfplumber.open(ruta) as pdf:
        for pagina in pdf.pages:
            t = pagina.extract_text()
            if t:
                texto.append(t)
    return "\n".join(texto).strip()


def consultar_gemini(client: genai.Client, texto: str) -> dict:
    """Envía el texto a Gemini y devuelve el JSON parseado."""
    respuesta = client.models.generate_content(
        model=MODELO,
        contents=PROMPT + texto,
    )
    raw = respuesta.text.strip()
    # Limpiar posibles bloques de código que Gemini añada
    if raw.startswith("```"):
        raw = raw.split("```")[1]
        if raw.startswith("json"):
            raw = raw[4:]
    raw = raw.strip()
    return json.loads(raw)


# ── Pipeline ──────────────────────────────────────────────────────

def main():
    if not FACTURAS_DIR.exists():
        print(f"ERROR: No se encontró la carpeta {FACTURAS_DIR}")
        sys.exit(1)

    SALIDA_CSV.parent.mkdir(exist_ok=True)

    archivos = sorted(FACTURAS_DIR.glob("*.pdf"))
    total    = len(archivos)

    if total == 0:
        print(f"ERROR: No hay PDFs en {FACTURAS_DIR}")
        sys.exit(1)

    print(f"Facturas encontradas: {total}")
    print(f"Modelo: {MODELO}")
    print(f"Salida: {SALIDA_CSV}\n")

    client = genai.Client(api_key=API_KEY)

    resultados = []
    errores    = 0

    with open(SALIDA_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=CAMPOS)
        writer.writeheader()

        for idx, ruta in enumerate(archivos, 1):
            archivo = ruta.name
            print(f"[{idx:>4}/{total}] {archivo[:55]:<55}", end=" ", flush=True)

            try:
                # 1. Extraer texto del PDF
                texto = extraer_texto_pdf(ruta)
                if not texto:
                    raise ValueError("PDF sin texto extraíble")

                # 2. Consultar Gemini
                datos = consultar_gemini(client, texto)

                # 3. Asegurar que siempre tenga el nombre del archivo
                datos["archivo"] = archivo
                resultados.append(datos)
                writer.writerow({c: datos.get(c, "") for c in CAMPOS})
                f.flush()

                valor   = datos.get("valor", "N/A")
                moneda  = datos.get("moneda", "")
                print(f"OK  ${valor} {moneda}")

            except json.JSONDecodeError as e:
                errores += 1
                print(f"ERR JSON: {e}")
                fila = {c: "" for c in CAMPOS}
                fila["archivo"] = archivo
                writer.writerow(fila)
                f.flush()

            except Exception as e:
                errores += 1
                msg = str(e)
                # Respetar rate limit de la API gratuita
                if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
                    print("Límite de API - esperando 60s...")
                    time.sleep(60)
                    # Reintentar
                    try:
                        datos = consultar_gemini(client, texto)
                        datos["archivo"] = archivo
                        resultados.append(datos)
                        writer.writerow({c: datos.get(c, "") for c in CAMPOS})
                        f.flush()
                        print(f"OK (reintento)  ${datos.get('valor', 'N/A')}")
                        continue
                    except Exception:
                        pass
                print(f"ERR: {msg[:60]}")
                fila = {c: "" for c in CAMPOS}
                fila["archivo"] = archivo
                writer.writerow(fila)
                f.flush()

    exitosas = total - errores
    print(f"\nListo: {exitosas}/{total} facturas extraidas correctamente")
    print(f"Archivo generado: {SALIDA_CSV}")


if __name__ == "__main__":
    main()

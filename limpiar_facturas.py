# Limpieza y estructuración de datos extraídos de facturas
import pandas as pd

# Leer el archivo CSV generado
facturas = pd.read_csv('facturas_extraidas.csv')

# Eliminar filas donde no se extrajo ningún dato relevante (excepto archivo y valor)
# Suponemos que al menos 'valor' debe estar presente
facturas = facturas.dropna(subset=['valor'])

# Limpiar columna 'valor' (quitar comas, signos de $ y convertir a float)
def limpiar_valor(x):
    if pd.isnull(x):
        return None
    x = str(x).replace(',', '').replace('$', '').strip()
    try:
        return float(x)
    except:
        return None
facturas['valor'] = facturas['valor'].apply(limpiar_valor)

# Limpiar columna 'impuestos' (igual que valor)
def limpiar_impuestos(x):
    if pd.isnull(x):
        return 0.0
    x = str(x).replace(',', '').replace('$', '').strip()
    try:
        return float(x)
    except:
        return 0.0
facturas['impuestos'] = facturas['impuestos'].apply(limpiar_impuestos)

# Rellenar moneda si está vacía con 'USD' por defecto
facturas['moneda'] = facturas['moneda'].replace('', 'USD')

# Rellenar NaN en proveedor, concepto, categoria con 'Desconocido'
for col in ['proveedor', 'concepto', 'categoria']:
    facturas[col] = facturas[col].fillna('Desconocido').replace('', 'Desconocido')

# Normalizar formato de fecha (si existe)
# Si no hay fecha, dejar en blanco
import numpy as np
from dateutil import parser

def normalizar_fecha(x):
    try:
        return parser.parse(str(x), dayfirst=False).strftime('%Y-%m-%d')
    except:
        return ''
facturas['fecha'] = facturas['fecha'].apply(normalizar_fecha)

# Guardar el resultado limpio
def clean_csv():
    facturas.to_csv('facturas_limpias.csv', index=False)
    print('Datos limpios guardados en facturas_limpias.csv')

if __name__ == '__main__':
    clean_csv()

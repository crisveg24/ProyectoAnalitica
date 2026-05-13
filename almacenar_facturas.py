# Almacenamiento de datos en base de datos SQLite
import sqlite3
import pandas as pd

# Leer los datos limpios
facturas = pd.read_csv('facturas_limpias.csv')

# Conectar a la base de datos (se crea si no existe)
conn = sqlite3.connect('facturas.db')
cursor = conn.cursor()

# Crear tabla si no existe
cursor.execute('''
CREATE TABLE IF NOT EXISTS facturas (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    archivo TEXT,
    fecha TEXT,
    proveedor TEXT,
    concepto TEXT,
    valor REAL,
    impuestos REAL,
    categoria TEXT,
    moneda TEXT
)
''')

# Insertar datos
for _, row in facturas.iterrows():
    cursor.execute('''
    INSERT INTO facturas (archivo, fecha, proveedor, concepto, valor, impuestos, categoria, moneda)
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (row['archivo'], row['fecha'], row['proveedor'], row['concepto'], row['valor'], row['impuestos'], row['categoria'], row['moneda']))

# Confirmar cambios y cerrar
conn.commit()
conn.close()

print('Datos almacenados en facturas.db')

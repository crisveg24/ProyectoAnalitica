import sqlite3

conn = sqlite3.connect('facturas.db')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM facturas')
total = cursor.fetchone()[0]

cursor.execute('SELECT SUM(valor) FROM facturas')
suma = cursor.fetchone()[0]

cursor.execute('SELECT SUM(impuestos) FROM facturas')
impuestos = cursor.fetchone()[0]

print('OK: Base de datos verificada:')
print(f'  - Total registros: {total}')
print(f'  - Total gastos: ${suma:,.2f}')
print(f'  - Total impuestos: ${impuestos:,.2f}')

conn.close()

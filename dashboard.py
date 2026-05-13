# Dashboard de analítica de facturas con Streamlit
import streamlit as st
import sqlite3
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Conectar a la base de datos
conn = sqlite3.connect('facturas.db')
facturas = pd.read_sql_query('SELECT * FROM facturas', conn)
conn.close()

# Título del dashboard
st.title('Dashboard de Analítica de Facturas')

# Métricas principales
col1, col2, col3 = st.columns(3)
with col1:
    total_gastos = facturas['valor'].sum()
    st.metric('Total Gastos', f'${total_gastos:,.2f}')
with col2:
    total_impuestos = facturas['impuestos'].sum()
    st.metric('Total Impuestos', f'${total_impuestos:,.2f}')
with col3:
    num_facturas = len(facturas)
    st.metric('Número de Facturas', num_facturas)

# Gráfico de gastos por proveedor
st.subheader('Gastos por Proveedor')
gastos_proveedor = facturas.groupby('proveedor')['valor'].sum().reset_index()
fig_proveedor = px.bar(gastos_proveedor, x='proveedor', y='valor', title='Gastos por Proveedor')
st.plotly_chart(fig_proveedor)

# Gráfico de gastos por categoría
st.subheader('Gastos por Categoría')
gastos_categoria = facturas.groupby('categoria')['valor'].sum().reset_index()
fig_categoria = px.pie(gastos_categoria, values='valor', names='categoria', title='Distribución por Categoría')
st.plotly_chart(fig_categoria)

# Tendencias en el tiempo (si hay fechas)
if facturas['fecha'].notna().any():
    st.subheader('Tendencias de Gastos en el Tiempo')
    facturas['fecha'] = pd.to_datetime(facturas['fecha'], errors='coerce')
    gastos_fecha = facturas.groupby(facturas['fecha'].dt.date)['valor'].sum().reset_index()
    fig_fecha = px.line(gastos_fecha, x='fecha', y='valor', title='Gastos por Fecha')
    st.plotly_chart(fig_fecha)

# Tabla de datos
st.subheader('Datos de Facturas')
st.dataframe(facturas)

# Análisis ejecutivo básico
st.subheader('Análisis Ejecutivo')
proveedor_max = gastos_proveedor.loc[gastos_proveedor['valor'].idxmax()]['proveedor']
categoria_max = gastos_categoria.loc[gastos_categoria['valor'].idxmax()]['categoria']
st.write(f'**Proveedor con mayor gasto:** {proveedor_max}')
st.write(f'**Categoría con mayor gasto:** {categoria_max}')
st.write(f'**Promedio de gasto por factura:** ${facturas["valor"].mean():,.2f}')
st.write('**Oportunidades de ahorro:** Revisar proveedores con gastos altos y buscar alternativas o negociaciones.')

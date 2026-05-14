# -*- coding: utf-8 -*-
"""
Dashboard interactivo de analítica de facturas.
Ejecutar desde la raíz del proyecto:
    streamlit run src/dashboard.py
"""

import sqlite3
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

BD = Path("datos/facturas.db")

st.set_page_config(page_title="Analitica de Facturas", layout="wide")
st.title("Dashboard de Analitica de Facturas")

# ── Cargar datos ──────────────────────────────────────────────────
if not BD.exists():
    st.error("No se encontro datos/facturas.db — ejecuta primero el pipeline completo.")
    st.stop()

conn     = sqlite3.connect(BD)
df       = pd.read_sql_query("SELECT * FROM facturas", conn)
conn.close()

if df.empty:
    st.warning("La base de datos esta vacia.")
    st.stop()

df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")

# ── KPIs ──────────────────────────────────────────────────────────
c1, c2, c3, c4 = st.columns(4)
c1.metric("Total Gastos",      f"${df['valor'].sum():,.2f}")
c2.metric("Total Impuestos",   f"${df['impuestos'].sum():,.2f}")
c3.metric("Numero de Facturas", len(df))
c4.metric("Gasto Promedio",    f"${df['valor'].mean():,.2f}")

st.divider()

# ── Fila 1: Proveedor + Categoria ────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.subheader("Gastos por Proveedor (Top 15)")
    top = (df.groupby("proveedor")["valor"]
             .sum()
             .nlargest(15)
             .reset_index()
             .sort_values("valor"))
    fig = px.bar(top, x="valor", y="proveedor", orientation="h",
                 labels={"valor": "Total ($)", "proveedor": ""},
                 color="valor", color_continuous_scale="Blues")
    fig.update_layout(showlegend=False, coloraxis_showscale=False, height=420)
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    st.subheader("Distribucion por Categoria")
    cat = df.groupby("categoria")["valor"].sum().reset_index()
    fig = px.pie(cat, values="valor", names="categoria",
                 color_discrete_sequence=px.colors.qualitative.Pastel)
    fig.update_traces(textposition="inside", textinfo="percent+label")
    fig.update_layout(showlegend=True, height=420)
    st.plotly_chart(fig, use_container_width=True)

# ── Fila 2: Tendencia temporal ────────────────────────────────────
if df["fecha"].notna().any():
    st.subheader("Tendencia de Gastos en el Tiempo")
    serie = (df.dropna(subset=["fecha"])
               .groupby(df["fecha"].dt.to_period("M").astype(str))["valor"]
               .sum()
               .reset_index()
               .rename(columns={"fecha": "mes"}))
    fig = px.line(serie, x="mes", y="valor", markers=True,
                  labels={"mes": "Mes", "valor": "Total ($)"})
    fig.update_layout(height=320)
    st.plotly_chart(fig, use_container_width=True)

# ── Fila 3: Tabla + Analisis ejecutivo ───────────────────────────
col_c, col_d = st.columns([2, 1])

with col_c:
    st.subheader("Detalle de Facturas")
    st.dataframe(
        df[["archivo", "fecha", "proveedor", "concepto",
            "valor", "impuestos", "categoria", "moneda"]],
        use_container_width=True, height=350
    )

with col_d:
    st.subheader("Analisis Ejecutivo")
    proveedor_top = (df.groupby("proveedor")["valor"].sum().idxmax())
    categoria_top = (df.groupby("categoria")["valor"].sum().idxmax())
    total_imp_pct = (df["impuestos"].sum() / df["valor"].sum() * 100
                     if df["valor"].sum() > 0 else 0)

    st.markdown(f"""
**Proveedor con mayor gasto:**
{proveedor_top}

**Categoria con mayor gasto:**
{categoria_top}

**Carga impositiva promedio:**
{total_imp_pct:.1f}% del total

**Oportunidades de ahorro:**
- Negociar con {proveedor_top} por su alto volumen
- Revisar gastos en categoría {categoria_top}
- Consolidar proveedores similares
    """)

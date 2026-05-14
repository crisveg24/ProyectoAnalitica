# -*- coding: utf-8 -*-
"""
Dashboard de Analítica de Facturas
Ejecutar: streamlit run src/dashboard.py
"""

import sqlite3
from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ── Configuración de página ───────────────────────────────────────
st.set_page_config(
    page_title="Analítica de Facturas",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Estilos ───────────────────────────────────────────────────────
st.markdown("""
<style>
    .metric-card {
        background: #1e2130;
        border-radius: 12px;
        padding: 20px;
        border-left: 4px solid;
        margin-bottom: 8px;
    }
    .stMetric label { font-size: 13px !important; color: #aaa !important; }
    .stMetric [data-testid="metric-container"] { background: #1e2130; border-radius: 10px; padding: 15px; }
    div[data-testid="column"] { padding: 0 6px; }
    .section-title { font-size: 16px; font-weight: 600; color: #e0e0e0; margin: 20px 0 10px 0; }
</style>
""", unsafe_allow_html=True)

# ── Carga de datos ────────────────────────────────────────────────
BD = Path("datos/facturas.db")

@st.cache_data(ttl=30)
def cargar_datos():
    if not BD.exists():
        return pd.DataFrame()
    conn = sqlite3.connect(BD)
    df = pd.read_sql("SELECT * FROM facturas", conn)
    conn.close()
    df["fecha"] = pd.to_datetime(df["fecha"], errors="coerce")
    df["mes"]   = df["fecha"].dt.to_period("M").astype(str)
    df["año"]   = df["fecha"].dt.year.astype("Int64")
    return df

df_original = cargar_datos()

if df_original.empty:
    st.error("⚠️ No se encontró datos/facturas.db — ejecuta primero el pipeline.")
    st.stop()

# ── Sidebar: Filtros ──────────────────────────────────────────────
with st.sidebar:
    st.title("📊 Analítica de Facturas")
    st.markdown("---")
    st.subheader("Filtros")

    categorias = sorted(df_original["categoria"].dropna().unique())
    sel_cat = st.multiselect("Categoría", categorias, default=categorias)

    años = sorted(df_original["año"].dropna().unique())
    if len(años) > 1:
        sel_años = st.multiselect("Año", años, default=años)
    else:
        sel_años = años

    proveedores = sorted(df_original["proveedor"].dropna().unique())
    sel_prov = st.multiselect("Proveedor", proveedores, default=proveedores)

    st.markdown("---")
    st.caption(f"Total registros en BD: **{len(df_original):,}**")
    if BD.exists():
        kb = BD.stat().st_size / 1024
        st.caption(f"Tamaño BD: **{kb:.0f} KB**")

# Aplicar filtros
df = df_original.copy()
if sel_cat:
    df = df[df["categoria"].isin(sel_cat)]
if sel_años:
    df = df[df["año"].isin(sel_años)]
if sel_prov:
    df = df[df["proveedor"].isin(sel_prov)]

# ── Título ────────────────────────────────────────────────────────
st.title("📊 Dashboard de Analítica de Facturas")
st.caption(f"Mostrando **{len(df):,}** facturas filtradas de **{len(df_original):,}** totales")
st.markdown("---")

# ── KPIs ──────────────────────────────────────────────────────────
c1, c2, c3, c4, c5 = st.columns(5)

total_val   = df["valor"].sum()
total_imp   = df["impuestos"].sum()
n_facturas  = len(df)
promedio    = df["valor"].mean() if n_facturas else 0
max_factura = df["valor"].max() if n_facturas else 0

c1.metric("💰 Total Gastos",     f"${total_val:,.2f}")
c2.metric("🧾 Total Impuestos",  f"${total_imp:,.2f}")
c3.metric("📄 N° Facturas",      f"{n_facturas:,}")
c4.metric("📈 Gasto Promedio",   f"${promedio:,.2f}")
c5.metric("⬆️ Factura Máxima",   f"${max_factura:,.2f}")

st.markdown("---")

# ── Fila 1: Barras horizontales + Pie ────────────────────────────
col1, col2 = st.columns([3, 2])

with col1:
    st.markdown('<p class="section-title">Gastos por Proveedor (Top 15)</p>', unsafe_allow_html=True)
    top_prov = (
        df.groupby("proveedor")["valor"].sum()
          .nlargest(15).reset_index()
          .sort_values("valor")
    )
    fig = px.bar(
        top_prov, x="valor", y="proveedor", orientation="h",
        color="valor", color_continuous_scale="Blues",
        labels={"valor": "Total ($)", "proveedor": ""},
    )
    fig.update_layout(
        height=380, showlegend=False, coloraxis_showscale=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e0e0e0", margin=dict(l=0, r=10, t=10, b=10),
        xaxis=dict(gridcolor="#333"), yaxis=dict(gridcolor="#333"),
    )
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.markdown('<p class="section-title">Distribución por Categoría</p>', unsafe_allow_html=True)
    cat_data = df.groupby("categoria")["valor"].sum().reset_index()
    fig = px.pie(
        cat_data, values="valor", names="categoria",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        hole=0.45,
    )
    fig.update_traces(textposition="outside", textinfo="percent+label")
    fig.update_layout(
        height=380, showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e0e0e0", margin=dict(l=0, r=0, t=10, b=10),
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Fila 2: Tendencia temporal ────────────────────────────────────
df_fechas = df.dropna(subset=["fecha"])
if not df_fechas.empty:
    st.markdown('<p class="section-title">Evolución de Gastos en el Tiempo</p>', unsafe_allow_html=True)

    col_a, col_b = st.columns([2, 1])
    with col_a:
        # Línea mensual
        serie = (
            df_fechas.groupby("mes")["valor"].sum()
            .reset_index().sort_values("mes")
        )
        fig = px.area(
            serie, x="mes", y="valor",
            labels={"mes": "Mes", "valor": "Total ($)"},
            color_discrete_sequence=["#4f8ef7"],
        )
        fig.update_traces(fill="tozeroy", fillcolor="rgba(79,142,247,0.15)")
        fig.update_layout(
            height=280, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
            font_color="#e0e0e0", margin=dict(l=0, r=10, t=10, b=10),
            xaxis=dict(gridcolor="#333", tickangle=-45),
            yaxis=dict(gridcolor="#333"),
        )
        st.plotly_chart(fig, use_container_width=True)

    with col_b:
        # Barras por año
        if df_fechas["año"].nunique() > 1:
            anual = df_fechas.groupby("año")["valor"].sum().reset_index()
            fig = px.bar(
                anual, x="año", y="valor",
                color="valor", color_continuous_scale="Teal",
                labels={"año": "Año", "valor": "Total ($)"},
            )
            fig.update_layout(
                height=280, showlegend=False, coloraxis_showscale=False,
                plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                font_color="#e0e0e0", margin=dict(l=0, r=0, t=10, b=10),
                xaxis=dict(gridcolor="#333"), yaxis=dict(gridcolor="#333"),
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Más datos históricos estarán disponibles con el dataset completo.")

# ── Fila 3: Top conceptos + Scatter ──────────────────────────────
col3, col4 = st.columns(2)

with col3:
    st.markdown('<p class="section-title">Gastos por Categoría y Proveedor</p>', unsafe_allow_html=True)
    cat_prov = df.groupby(["categoria", "proveedor"])["valor"].sum().reset_index()
    fig = px.bar(
        cat_prov, x="categoria", y="valor", color="proveedor",
        barmode="stack", labels={"valor": "Total ($)", "categoria": "Categoría"},
        color_discrete_sequence=px.colors.qualitative.Set2,
    )
    fig.update_layout(
        height=300, plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e0e0e0", margin=dict(l=0, r=0, t=10, b=10),
        xaxis=dict(gridcolor="#333"), yaxis=dict(gridcolor="#333"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
    )
    st.plotly_chart(fig, use_container_width=True)

with col4:
    st.markdown('<p class="section-title">Distribución de Montos por Categoría</p>', unsafe_allow_html=True)
    fig = px.box(
        df[df["valor"] > 0], x="categoria", y="valor",
        color="categoria",
        color_discrete_sequence=px.colors.qualitative.Pastel,
        labels={"categoria": "", "valor": "Monto ($)"},
    )
    fig.update_layout(
        height=300, showlegend=False,
        plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
        font_color="#e0e0e0", margin=dict(l=0, r=0, t=10, b=10),
        xaxis=dict(gridcolor="#333"), yaxis=dict(gridcolor="#333"),
    )
    st.plotly_chart(fig, use_container_width=True)

# ── Análisis Ejecutivo ────────────────────────────────────────────
st.markdown("---")
st.markdown('<p class="section-title">🧠 Análisis Ejecutivo</p>', unsafe_allow_html=True)

ea1, ea2, ea3 = st.columns(3)

with ea1:
    st.markdown("##### 🏆 Principales Hallazgos")
    if not df.empty:
        top_p   = df.groupby("proveedor")["valor"].sum().idxmax()
        top_c   = df.groupby("categoria")["valor"].sum().idxmax()
        pct_top = df[df["proveedor"] == top_p]["valor"].sum() / total_val * 100 if total_val else 0
        st.markdown(f"""
- **Proveedor líder:** {top_p} ({pct_top:.1f}% del gasto)
- **Categoría mayor:** {top_c}
- **Facturas procesadas:** {n_facturas:,}
- **Gasto total:** ${total_val:,.2f}
- **Carga impositiva:** {(total_imp/total_val*100 if total_val else 0):.1f}%
        """)

with ea2:
    st.markdown("##### ⚠️ Oportunidades de Ahorro")
    if not df.empty:
        prov_gastos = df.groupby("proveedor")["valor"].sum().nlargest(3)
        st.markdown("**Top 3 proveedores a negociar:**")
        for p, v in prov_gastos.items():
            pct = v / total_val * 100 if total_val else 0
            st.markdown(f"- {p}: ${v:,.0f} ({pct:.1f}%)")
        st.markdown("")
        st.markdown("**Recomendación:** Consolidar pedidos con el proveedor principal para obtener descuentos por volumen.")

with ea3:
    st.markdown("##### 📅 Comportamiento Temporal")
    if not df_fechas.empty:
        mes_max = df_fechas.groupby("mes")["valor"].sum().idxmax()
        mes_min = df_fechas.groupby("mes")["valor"].sum().idxmin()
        rango   = f"{df_fechas['fecha'].min().strftime('%Y') if pd.notna(df_fechas['fecha'].min()) else 'N/A'} – {df_fechas['fecha'].max().strftime('%Y') if pd.notna(df_fechas['fecha'].max()) else 'N/A'}"
        st.markdown(f"""
- **Período:** {rango}
- **Mes de mayor gasto:** {mes_max}
- **Mes de menor gasto:** {mes_min}
- **Promedio mensual:** ${df_fechas.groupby("mes")["valor"].sum().mean():,.2f}
        """)
    else:
        st.info("Sin datos de fecha disponibles.")

# ── Tabla detallada ───────────────────────────────────────────────
st.markdown("---")
with st.expander("📋 Ver detalle de facturas", expanded=False):
    cols_mostrar = ["archivo", "fecha", "proveedor", "concepto", "valor", "impuestos", "categoria", "moneda"]
    df_show = df[cols_mostrar].copy()
    df_show["fecha"] = df_show["fecha"].astype(str)
    df_show["valor"] = df_show["valor"].map(lambda x: f"${x:,.2f}" if pd.notna(x) else "")
    df_show["impuestos"] = df_show["impuestos"].map(lambda x: f"${x:,.2f}" if pd.notna(x) else "")
    st.dataframe(df_show, use_container_width=True, height=400)
    csv = df[cols_mostrar].to_csv(index=False).encode("utf-8")
    st.download_button("⬇️ Descargar CSV", csv, "facturas_filtradas.csv", "text/csv")

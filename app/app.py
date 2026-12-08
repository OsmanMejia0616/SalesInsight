import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from pathlib import Path

st.set_page_config(
    page_title="SalesInsight | Analytics",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded",
)

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"

# ---------- Identidad visual ----------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
:root { --ink:#17243A; --muted:#718096; --accent:#147D78; --line:#E7ECF2; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:#F5F7FA; color:var(--ink); }
[data-testid="stHeader"] { background:rgba(245,247,250,.92); }
.block-container { padding-top:2rem; padding-bottom:3rem; max-width:1500px; }
h1,h2,h3 { font-family:'Manrope',sans-serif; color:#17243A; letter-spacing:-.4px; }
h1 { font-size:2.05rem !important; font-weight:800 !important; }
h2 { font-size:1.25rem !important; font-weight:700 !important; }
h3 { font-size:1.02rem !important; font-weight:700 !important; }
[data-testid="stSidebar"] { background:#142238; }
[data-testid="stSidebar"] * { color:#EAF0F7 !important; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#B9C7D8 !important; }
[data-testid="stMetric"] {
  background:#FFFFFF; border:1px solid var(--line); border-radius:14px;
  padding:17px 19px; box-shadow:0 3px 12px rgba(25,45,75,.04);
}
[data-testid="stMetricLabel"] { color:#718096 !important; font-size:.82rem; font-weight:600; }
[data-testid="stMetricValue"] { color:#17243A !important; font-family:'Manrope',sans-serif; font-size:1.65rem; }
[data-testid="stMetricDelta"] { font-size:.75rem; }
[data-testid="stTabs"] button { font-weight:600; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
div[data-testid="stAlert"] { border-radius:12px; }
section[data-testid="stSidebar"] .stDateInput input { color:#17243A !important; }
div[data-testid="stVerticalBlock"] div:has(> .section-anchor) { margin-top:.5rem; }
.brand-line { height:4px; width:54px; background:#26A69A; border-radius:8px; margin:7px 0 18px; }
.eyebrow { color:#147D78; font-size:.72rem; font-weight:700; letter-spacing:1.4px; text-transform:uppercase; }
.subtitle { color:#718096; font-size:.94rem; margin-top:-8px; }
.panel-note { color:#718096; font-size:.82rem; }
</style>
""", unsafe_allow_html=True)

# ---------- Datos ----------
@st.cache_data
def load_data():
    ventas = pd.read_csv(DATA / "ventas.csv", parse_dates=["fecha"])
    clientes = pd.read_csv(DATA / "clientes.csv")
    rfm = pd.read_csv(DATA / "clientes_rfm_segmentados.csv")
    return ventas, clientes, rfm

ventas, clientes, rfm = load_data()

# ---------- Barra lateral ----------
with st.sidebar:
    st.markdown("## 📈 SalesInsight")
    st.markdown("**SALES ANALYTICS PLATFORM**")
    st.divider()
    st.markdown("### Panel de control")
    min_d = ventas.fecha.min().date()
    max_d = ventas.fecha.max().date()
    rango = st.date_input(
        "Período de análisis",
        value=(min_d, max_d),
        min_value=min_d,
        max_value=max_d,
        format="DD/MM/YYYY",
    )
    if isinstance(rango, (tuple, list)) and len(rango) == 2:
        v = ventas[(ventas.fecha.dt.date >= rango[0]) & (ventas.fecha.dt.date <= rango[1])].copy()
    else:
        v = ventas.copy()
    st.divider()
    st.markdown("**Acerca del proyecto**")
    st.caption("Herramienta académica para explorar el comportamiento de ventas y segmentar clientes.")
    st.caption("Fuente: dataset simulado · Año 2025")
    st.markdown("---")
    st.caption("SalesInsight · Ciencia de Datos II")

# ---------- Encabezado ----------
head_a, head_b = st.columns([4, 1])
with head_a:
    st.markdown('<div class="eyebrow">Business intelligence · Perfumería</div>', unsafe_allow_html=True)
    st.title("Resumen ejecutivo")
    st.markdown('<p class="subtitle">Monitoreo de ventas, desempeño de productos y comportamiento de clientes.</p>', unsafe_allow_html=True)
with head_b:
    st.markdown("<div style='text-align:right;padding-top:18px;color:#718096;font-size:.8rem'>", unsafe_allow_html=True)
    st.markdown("**ENTORNO DEMO**")
    st.markdown("</div>", unsafe_allow_html=True)
st.markdown('<div class="brand-line"></div>', unsafe_allow_html=True)

if v.empty:
    st.warning("No hay ventas registradas para el período seleccionado. Ajustá el filtro de fechas.")
    st.stop()

# ---------- Indicadores ----------
ingresos = v.total_venta.sum()
transacciones = v.id_venta.nunique()
unidades = int(v.cantidad.sum())
clientes_activos = v.id_cliente.nunique()
ticket = ingresos / transacciones if transacciones else 0

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Ingresos totales", f"L {ingresos:,.0f}")
k2.metric("Transacciones", f"{transacciones:,}")
k3.metric("Unidades vendidas", f"{unidades:,}")
k4.metric("Clientes activos", f"{clientes_activos:,}")
k5.metric("Ticket promedio", f"L {ticket:,.0f}")

st.write("")
tab_resumen, tab_clientes, tab_datos = st.tabs(["  Resumen  ", "  Segmentación de clientes  ", "  Datos  "])

# ---------- Configuración de gráficos ----------
palette = ["#147D78", "#4C78A8", "#E3A64B", "#8A78B8"]
layout_common = dict(
    template="plotly_white",
    paper_bgcolor="rgba(255,255,255,0)",
    plot_bgcolor="#FFFFFF",
    font=dict(family="DM Sans, sans-serif", color="#526176", size=12),
    margin=dict(l=18, r=18, t=28, b=18),
)
config = {"displayModeBar": False, "responsive": True}

with tab_resumen:
    left, right = st.columns([1.15, 1])
    with left:
        st.subheader("Evolución de ingresos")
        mensual = (v.assign(mes=v.fecha.dt.to_period("M").dt.to_timestamp())
                     .groupby("mes", as_index=False).total_venta.sum())
        fig = px.area(mensual, x="mes", y="total_venta", markers=True)
        fig.update_traces(line_color="#147D78", fillcolor="rgba(20,125,120,.12)",
                          marker=dict(size=6, color="#147D78"))
        fig.update_layout(**layout_common, xaxis_title="", yaxis_title="Ingresos (L)")
        fig.update_yaxes(tickprefix="L ", separatethousands=True, gridcolor="#EDF1F5", zeroline=False)
        fig.update_xaxes(showgrid=False)
        st.plotly_chart(fig, use_container_width=True, config=config)
    with right:
        st.subheader("Productos más vendidos")
        productos = (v.groupby("producto", as_index=False).cantidad.sum()
                       .sort_values("cantidad", ascending=True).tail(8))
        fig = px.bar(productos, x="cantidad", y="producto", orientation="h",
                     text="cantidad", color_discrete_sequence=["#4C78A8"])
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_layout(**layout_common, xaxis_title="Unidades", yaxis_title="",
                          showlegend=False, height=370)
        fig.update_xaxes(showgrid=True, gridcolor="#EDF1F5")
        fig.update_yaxes(showgrid=False)
        st.plotly_chart(fig, use_container_width=True, config=config)

    st.subheader("Lecturas rápidas")
    a, b, c = st.columns(3)
    best_product = v.groupby("producto").cantidad.sum().idxmax()
    best_month = mensual.loc[mensual.total_venta.idxmax(), "mes"].strftime("%B %Y") if not mensual.empty else "N/D"
    a.info(f"**Producto líder**\n\n{best_product}")
    b.info(f"**Mes con mayores ingresos**\n\n{best_month}")
    c.info(f"**Ingreso promedio por venta**\n\nL {ticket:,.2f}")

with tab_clientes:
    st.subheader("Segmentación RFM con K-Means")
    st.markdown('<p class="panel-note">La segmentación utiliza recencia, frecuencia y valor monetario para identificar patrones de compra.</p>', unsafe_allow_html=True)

    cluster_summary = (rfm.groupby("cluster")
        .agg(clientes=("id_cliente", "count"),
             recencia=("recencia_dias", "mean"),
             frecuencia=("frecuencia", "mean"),
             gasto=("valor_monetario", "mean"))
        .reset_index())
    labels = {
        int(row.cluster): f"Grupo {int(row.cluster)} · {int(row.clientes)} clientes"
        for _, row in cluster_summary.iterrows()
    }
    cards = st.columns(len(cluster_summary))
    for col, (_, row) in zip(cards, cluster_summary.iterrows()):
        with col:
            st.metric(labels[int(row.cluster)], f"L {row.gasto:,.0f}", f"{row.frecuencia:.1f} compras promedio")
            st.caption(f"Recencia media: {row.recencia:.1f} días")

    left, right = st.columns([1.1, 1])
    with left:
        st.markdown("#### Mapa de clientes")
        fig = px.scatter(
            rfm, x="frecuencia", y="valor_monetario", color=rfm.cluster.astype(str),
            color_discrete_sequence=palette, hover_data=["id_cliente", "recencia_dias"],
            labels={"frecuencia":"Frecuencia de compra", "valor_monetario":"Valor monetario (L)", "color":"Segmento"},
        )
        fig.update_traces(marker=dict(size=10, opacity=.78, line=dict(width=1, color="white")))
        fig.update_layout(**layout_common, xaxis_title="Frecuencia de compra",
                          yaxis_title="Gasto acumulado (L)", height=430, legend_title="Segmento")
        fig.update_xaxes(gridcolor="#EDF1F5")
        fig.update_yaxes(gridcolor="#EDF1F5", tickprefix="L ")
        st.plotly_chart(fig, use_container_width=True, config=config)
    with right:
        st.markdown("#### Perfil de los segmentos")
        chart = cluster_summary.copy()
        chart["segmento"] = chart.cluster.map(lambda x: f"Grupo {int(x)}")
        fig = px.bar(chart, x="segmento", y="clientes", color="segmento",
                     color_discrete_sequence=palette, text="clientes")
        fig.update_traces(textposition="outside")
        fig.update_layout(**layout_common, showlegend=False, xaxis_title="", yaxis_title="Clientes", height=430)
        fig.update_yaxes(gridcolor="#EDF1F5")
        st.plotly_chart(fig, use_container_width=True, config=config)

    st.markdown("#### Recomendaciones comerciales orientativas")
    rec_text = {
        0: "Evaluar estrategias de fidelización y beneficios exclusivos para conservar su recurrencia.",
        1: "Impulsar recompra mediante novedades, recomendaciones y promociones segmentadas.",
        2: "Considerar campañas de reactivación y comunicación personalizada para incentivar una nueva compra.",
    }
    for _, row in cluster_summary.iterrows():
        cluster_id = int(row.cluster)
        st.markdown(
            f"**Grupo {cluster_id}** · {int(row.clientes)} clientes  \n"
            f"Recencia media: {row.recencia:.1f} días · Frecuencia media: {row.frecuencia:.1f} · "
            f"Gasto medio: L {row.gasto:,.2f}  \n"
            f"{rec_text.get(cluster_id, 'Analizar el perfil del grupo para definir acciones comerciales adecuadas.')}"
        )
        st.divider()

    st.markdown("#### Detalle de clientes")
    st.dataframe(
        rfm.sort_values("valor_monetario", ascending=False).rename(columns={
            "id_cliente":"ID cliente", "ultima_compra":"Última compra",
            "frecuencia":"Frecuencia", "valor_monetario":"Valor monetario (L)",
            "recencia_dias":"Recencia (días)", "cluster":"Grupo"
        }),
        use_container_width=True, hide_index=True
    )

with tab_datos:
    st.subheader("Exploración del conjunto de datos")
    d1, d2 = st.columns(2)
    d1.metric("Registros de ventas", f"{len(ventas):,}")
    d2.metric("Clientes registrados", f"{len(clientes):,}")
    st.markdown("#### Vista previa de ventas")
    st.dataframe(v.sort_values("fecha", ascending=False), use_container_width=True, hide_index=True)
    st.download_button(
        "⬇ Descargar ventas filtradas (CSV)",
        data=v.to_csv(index=False).encode("utf-8-sig"),
        file_name="salesinsight_ventas_filtradas.csv",
        mime="text/csv",
    )

st.markdown("---")
st.caption("SalesInsight · Proyecto académico de Ciencia de Datos II. Dataset y resultados simulados; no representan ventas reales.")

import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

# ─────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="Schnellecke | Dashboard Armazém",
    page_icon="🏭",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─────────────────────────────────────────────
# CSS PERSONALIZADO
# ─────────────────────────────────────────────
st.markdown("""
<style>
    /* Fundo geral */
    .stApp {
        background-color: #0F1923;
        color: #E8EDF2;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1B3A6B 0%, #0F2744 100%);
    }
    [data-testid="stSidebar"] * {
        color: #D6E4F0 !important;
    }

    /* Título do sidebar */
    .sidebar-title {
        font-size: 1.3rem;
        font-weight: 800;
        color: #FFFFFF !important;
        letter-spacing: 0.04em;
        padding-bottom: 0.3rem;
        border-bottom: 2px solid #E8A020;
        margin-bottom: 1rem;
    }

    /* Cards KPI */
    .kpi-card {
        background: linear-gradient(135deg, #1B3A6B 0%, #1a2e4a 100%);
        border-radius: 14px;
        padding: 1.2rem 1.5rem;
        border-left: 4px solid #E8A020;
        box-shadow: 0 4px 20px rgba(0,0,0,0.35);
        transition: transform 0.2s;
    }
    .kpi-card:hover { transform: translateY(-3px); }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #8AAFD4;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 2rem;
        font-weight: 800;
        color: #FFFFFF;
        line-height: 1.1;
    }
    .kpi-sub {
        font-size: 0.78rem;
        color: #6FA3D4;
        margin-top: 0.3rem;
    }
    .kpi-icon {
        font-size: 1.6rem;
        float: right;
        margin-top: -0.3rem;
    }

    /* Alerta */
    .alert-card {
        background: linear-gradient(135deg, #5C2A00 0%, #3D1A00 100%);
        border-radius: 14px;
        padding: 1.2rem 1.5rem;
        border-left: 4px solid #E8A020;
        box-shadow: 0 4px 20px rgba(0,0,0,0.35);
    }
    .alert-label {
        font-size: 0.78rem;
        font-weight: 600;
        letter-spacing: 0.1em;
        text-transform: uppercase;
        color: #E8A020;
        margin-bottom: 0.35rem;
    }
    .alert-value {
        font-size: 2rem;
        font-weight: 800;
        color: #FFBE5A;
        line-height: 1.1;
    }
    .alert-sub { font-size: 0.78rem; color: #C8841A; margin-top: 0.3rem; }

    /* Secção título */
    .section-header {
        font-size: 1.05rem;
        font-weight: 700;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        color: #8AAFD4;
        border-bottom: 1px solid #1B3A6B;
        padding-bottom: 0.4rem;
        margin: 1.5rem 0 0.8rem 0;
    }

    /* Tabela */
    [data-testid="stDataFrame"] { border-radius: 10px; overflow: hidden; }

    /* Plotly transparente */
    .js-plotly-plot .plotly { background: transparent !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CORES
# ─────────────────────────────────────────────
DARK_BLUE   = "#1B3A6B"
MID_BLUE    = "#2E6DA4"
LIGHT_BLUE  = "#D6E4F0"
ACCENT      = "#E8A020"
GRAY        = "#8AAFD4"
BG          = "#0F1923"
CARD_BG     = "rgba(27,58,107,0.5)"

PLOTLY_TEMPLATE = dict(
    layout=dict(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(15,25,35,0.6)",
        font=dict(color="#D6E4F0", family="Inter, sans-serif"),
        title_font_color="#FFFFFF",
        legend=dict(bgcolor="rgba(0,0,0,0)"),
        xaxis=dict(gridcolor="#1B3A6B", zerolinecolor="#1B3A6B"),
        yaxis=dict(gridcolor="#1B3A6B", zerolinecolor="#1B3A6B"),
        colorway=[MID_BLUE, ACCENT, "#3DA4AB", "#8B5CF6", "#10B981", "#F43F5E"],
    )
)


# ─────────────────────────────────────────────
# CARREGAR DADOS
# ─────────────────────────────────────────────
@st.cache_data
def load_data():
    csv_path = os.path.join(os.path.dirname(__file__), "movimentacao_armazem_schnellecke.csv")
    df = pd.read_csv(csv_path, sep=";", encoding="utf-8-sig")
    df["data"] = pd.to_datetime(df["data"])
    df["mes_nome"] = df["data"].dt.strftime("%b")
    df["mes_num"]  = df["data"].dt.month
    df["dia_semana"] = df["data"].dt.day_name()
    return df

df_all = load_data()

# ─────────────────────────────────────────────
# SIDEBAR — FILTROS
# ─────────────────────────────────────────────
with st.sidebar:
    st.markdown('<div class="sidebar-title">🏭 Schnellecke Logistics</div>', unsafe_allow_html=True)
    st.caption("Armazém · Vila Nova de Famalicão · 2024")
    st.markdown("---")

    st.markdown("**🔎 Filtros**")

    turnos_disp = ["Todos"] + sorted(df_all["turno"].unique().tolist())
    turno_sel = st.selectbox("Turno", turnos_disp)

    meses_disp = ["Todos os meses"] + [
        f"{i:02d} – {m}" for i, m in
        df_all[["mes_num","mes_nome"]].drop_duplicates().sort_values("mes_num").values
    ]
    mes_sel = st.selectbox("Mês", meses_disp)

    operadores_disp = ["Todos"] + sorted(df_all["operador_id"].unique().tolist())
    op_sel = st.multiselect("Operadores", operadores_disp[1:], default=operadores_disp[1:])

    tipos_disp = sorted(df_all["tipo_movimento"].unique().tolist())
    tipos_sel = st.multiselect("Tipo de Movimento", tipos_disp, default=tipos_disp)

    st.markdown("---")
    st.caption("Dados sintéticos gerados para análise interna.")

# ─────────────────────────────────────────────
# APLICAR FILTROS
# ─────────────────────────────────────────────
df = df_all.copy()

if turno_sel != "Todos":
    df = df[df["turno"] == turno_sel]

if mes_sel != "Todos os meses":
    mes_num = int(mes_sel.split(" – ")[0])
    df = df[df["mes_num"] == mes_num]

if op_sel:
    df = df[df["operador_id"].isin(op_sel)]

if tipos_sel:
    df = df[df["tipo_movimento"].isin(tipos_sel)]

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
<h1 style="font-size:2rem; font-weight:900; color:#FFFFFF; margin-bottom:0.1rem;">
    🏭 Dashboard · Movimentação de Armazém
</h1>
<p style="color:#8AAFD4; font-size:0.95rem; margin-top:0;">
    Schnellecke Logistics — Vila Nova de Famalicão | 2024
</p>
""", unsafe_allow_html=True)

if df.empty:
    st.warning("⚠️ Sem dados para os filtros selecionados. Ajuste os filtros na barra lateral.")
    st.stop()

# ─────────────────────────────────────────────
# KPIs — LINHA 1
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">📊 Indicadores Chave (KPIs)</div>', unsafe_allow_html=True)

total_mov    = len(df)
total_avarias= int(df["avaria"].sum())
taxa_avaria  = round((total_avarias / total_mov) * 100, 1)
tempo_medio  = round(df["tempo_ciclo_min"].mean(), 1)
num_ops      = df["operador_id"].nunique()
mov_freq     = df["tipo_movimento"].value_counts().idxmax()

c1, c2, c3, c4, c5, c6 = st.columns(6)

def kpi(col, icon, label, value, sub, alert=False):
    css_class = "alert-card" if alert else "kpi-card"
    val_class = "alert-value" if alert else "kpi-value"
    lbl_class = "alert-label" if alert else "kpi-label"
    sub_class = "alert-sub" if alert else "kpi-sub"
    col.markdown(f"""
    <div class="{css_class}">
        <span class="kpi-icon">{icon}</span>
        <div class="{lbl_class}">{label}</div>
        <div class="{val_class}">{value}</div>
        <div class="{sub_class}">{sub}</div>
    </div>
    """, unsafe_allow_html=True)

kpi(c1, "📦", "Total Movimentos", f"{total_mov:,}".replace(",", "."), "registos no período")
kpi(c2, "⏱️", "Tempo Médio Ciclo", f"{tempo_medio} min", "por movimento")
kpi(c3, "🔧", "Taxa de Avaria", f"{taxa_avaria}%",
    f"{total_avarias} avarias totais", alert=(taxa_avaria > 5))
kpi(c4, "👷", "Operadores Ativos", str(num_ops), "no período filtrado")
kpi(c5, "🔄", "Mov. Mais Frequente", mov_freq, "tipo de operação")
kpi(c6, "📅", "Produtos Distintos", str(df["produto"].nunique()), "referências ativas")

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# LINHA 2 — Movimentos por Tipo | Evolução Mensal
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">📈 Volume de Movimentos</div>', unsafe_allow_html=True)
col_a, col_b = st.columns([1, 1.6])

with col_a:
    contagem = df["tipo_movimento"].value_counts().reset_index()
    contagem.columns = ["Tipo", "Quantidade"]
    fig = px.bar(
        contagem, x="Quantidade", y="Tipo", orientation="h",
        color="Quantidade", color_continuous_scale=["#1B3A6B", "#2E6DA4", "#E8A020"],
        text="Quantidade", title="Movimentos por Tipo"
    )
    fig.update_traces(textposition="outside", textfont_size=11)
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], showlegend=False,
                      coloraxis_showscale=False, height=320,
                      margin=dict(l=10, r=20, t=40, b=10))
    fig.update_yaxes(categoryorder="total ascending")
    st.plotly_chart(fig, use_container_width=True)

with col_b:
    mensal = df.groupby(["mes_num","mes_nome"]).size().reset_index(name="movimentos")
    mensal = mensal.sort_values("mes_num")
    fig = go.Figure()
    fig.add_trace(go.Scatter(
        x=mensal["mes_nome"], y=mensal["movimentos"],
        mode="lines+markers+text",
        line=dict(color=MID_BLUE, width=3),
        marker=dict(size=9, color=ACCENT, line=dict(color="white", width=2)),
        fill="tozeroy", fillcolor="rgba(46,109,164,0.18)",
        text=mensal["movimentos"], textposition="top center",
        textfont=dict(size=10, color=LIGHT_BLUE), name="Movimentos"
    ))
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], title="Evolução Mensal de Movimentos",
                      height=320, margin=dict(l=10, r=10, t=40, b=10),
                      xaxis_title="Mês", yaxis_title="Nº de Movimentos")
    st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# LINHA 3 — Turno: Tempo & Avaria
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">🌙 Análise por Turno</div>', unsafe_allow_html=True)
col_c, col_d = st.columns(2)

with col_c:
    tempo_turno = df.groupby("turno")["tempo_ciclo_min"].mean().reset_index()
    tempo_turno.columns = ["Turno", "Tempo Médio (min)"]
    tempo_turno["Cor"] = tempo_turno["Turno"].apply(
        lambda t: ACCENT if t == "Noite" else MID_BLUE)
    fig = px.bar(
        tempo_turno, x="Turno", y="Tempo Médio (min)",
        color="Turno",
        color_discrete_map={"Noite": ACCENT, "Manhã": MID_BLUE, "Tarde": "#3DA4AB"},
        text=tempo_turno["Tempo Médio (min)"].apply(lambda v: f"{v:.1f} min"),
        title="Tempo Médio de Ciclo por Turno"
    )
    fig.update_traces(textposition="outside", textfont_size=12)
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], showlegend=False,
                      height=320, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, use_container_width=True)

with col_d:
    avaria_turno = df.groupby("turno")["avaria"].agg(["mean","sum"]).reset_index()
    avaria_turno.columns = ["Turno", "Taxa (%)", "Total"]
    avaria_turno["Taxa (%)"] = (avaria_turno["Taxa (%)"] * 100).round(1)
    fig = px.bar(
        avaria_turno, x="Turno", y="Taxa (%)",
        color="Turno",
        color_discrete_map={"Noite": ACCENT, "Manhã": MID_BLUE, "Tarde": "#3DA4AB"},
        text=avaria_turno["Taxa (%)"].apply(lambda v: f"{v:.1f}%"),
        title="Taxa de Avaria por Turno (%)"
    )
    fig.update_traces(textposition="outside", textfont_size=12)
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], showlegend=False,
                      height=320, margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# LINHA 4 — Operadores
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">👷 Desempenho por Operador</div>', unsafe_allow_html=True)
col_e, col_f = st.columns(2)

with col_e:
    prod_op = df.groupby("operador_id").size().reset_index(name="Movimentos")
    prod_op = prod_op.sort_values("Movimentos", ascending=False)
    fig = px.bar(
        prod_op, x="operador_id", y="Movimentos",
        color="Movimentos",
        color_continuous_scale=["#1B3A6B", "#2E6DA4", "#59A6DA"],
        text="Movimentos", title="Volume de Movimentos por Operador"
    )
    fig.update_traces(textposition="outside", textfont_size=11)
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], showlegend=False,
                      coloraxis_showscale=False, height=320,
                      margin=dict(l=10, r=10, t=40, b=10),
                      xaxis_title="Operador", yaxis_title="Movimentos")
    st.plotly_chart(fig, use_container_width=True)

with col_f:
    avaria_op = df.groupby("operador_id").agg(
        Avarias=("avaria","sum"),
        Total=("avaria","count")
    ).reset_index()
    avaria_op["Taxa (%)"] = (avaria_op["Avarias"] / avaria_op["Total"] * 100).round(1)
    media_av = avaria_op["Avarias"].mean()
    avaria_op = avaria_op.sort_values("Avarias", ascending=False)
    avaria_op["Cor"] = avaria_op["Avarias"].apply(
        lambda v: ACCENT if v > media_av * 1.15 else MID_BLUE)
    fig = px.bar(
        avaria_op, x="operador_id", y="Avarias",
        color="Cor", color_discrete_map="identity",
        text="Avarias", title="Total de Avarias por Operador"
    )
    media_line = int(media_av)
    fig.add_hline(y=media_av, line_dash="dash", line_color=LIGHT_BLUE, line_width=1.5,
                  annotation_text=f"Média: {media_av:.1f}", annotation_position="top right",
                  annotation_font_color=LIGHT_BLUE)
    fig.update_traces(textposition="outside", textfont_size=11)
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], showlegend=False,
                      height=320, margin=dict(l=10, r=10, t=40, b=10),
                      xaxis_title="Operador", yaxis_title="Avarias")
    st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# LINHA 5 — Heatmap Zonas + Produtos
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">🗺️ Fluxo de Zonas & Produtos</div>', unsafe_allow_html=True)
col_g, col_h = st.columns([1.4, 1])

with col_g:
    heatmap_df = df.groupby(["zona_origem","zona_destino"]).size().reset_index(name="Movimentos")
    pivot = heatmap_df.pivot(index="zona_origem", columns="zona_destino", values="Movimentos").fillna(0)
    fig = px.imshow(
        pivot, color_continuous_scale=["#0F1923","#1B3A6B","#2E6DA4","#E8A020"],
        text_auto=True, aspect="auto",
        title="Mapa de Calor — Fluxo Origem → Destino"
    )
    fig.update_traces(textfont_size=11)
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], height=380,
                      margin=dict(l=10, r=10, t=50, b=10),
                      xaxis_title="Zona Destino", yaxis_title="Zona Origem")
    st.plotly_chart(fig, use_container_width=True)

with col_h:
    top_prod = df["produto"].value_counts().reset_index()
    top_prod.columns = ["Produto", "Quantidade"]
    fig = px.pie(
        top_prod, names="Produto", values="Quantidade",
        color_discrete_sequence=[MID_BLUE, ACCENT, "#3DA4AB", "#8B5CF6", "#10B981", "#F43F5E", "#F59E0B"],
        title="Distribuição por Produto",
        hole=0.42
    )
    fig.update_traces(textposition="inside", textinfo="percent+label",
                      textfont_size=11, pull=[0.04]*len(top_prod))
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], height=380,
                      margin=dict(l=10, r=10, t=50, b=10),
                      showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# LINHA 6 — Boxplot tempo ciclo + Scatter produtividade
# ─────────────────────────────────────────────
st.markdown('<div class="section-header">📉 Análise de Tempos & Produtividade</div>', unsafe_allow_html=True)
col_i, col_j = st.columns(2)

with col_i:
    fig = px.box(
        df, x="turno", y="tempo_ciclo_min", color="turno",
        color_discrete_map={"Noite": ACCENT, "Manhã": MID_BLUE, "Tarde": "#3DA4AB"},
        title="Distribuição de Tempos de Ciclo por Turno",
        points="outliers"
    )
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], showlegend=False,
                      height=340, margin=dict(l=10, r=10, t=40, b=10),
                      xaxis_title="Turno", yaxis_title="Tempo de Ciclo (min)")
    st.plotly_chart(fig, use_container_width=True)

with col_j:
    scatter_df = df.groupby("operador_id").agg(
        Movimentos=("palete_id","count"),
        Tempo_Medio=("tempo_ciclo_min","mean"),
        Avarias=("avaria","sum")
    ).reset_index()
    fig = px.scatter(
        scatter_df, x="Tempo_Medio", y="Movimentos", size="Avarias",
        color="Avarias", color_continuous_scale=["#2E6DA4","#E8A020","#E85D20"],
        text="operador_id",
        title="Produtividade vs. Tempo Médio por Operador",
        labels={"Tempo_Medio": "Tempo Médio (min)", "Movimentos": "Total de Movimentos"}
    )
    fig.update_traces(textposition="top center", textfont_size=11)
    fig.update_layout(**PLOTLY_TEMPLATE["layout"], height=340,
                      margin=dict(l=10, r=10, t=40, b=10))
    st.plotly_chart(fig, use_container_width=True)

# ─────────────────────────────────────────────
# TABELA DE DADOS DETALHADOS
# ─────────────────────────────────────────────
with st.expander("🔍 Ver Dados Detalhados", expanded=False):
    st.markdown(f"**{len(df):,} registos** encontrados com os filtros actuais.".replace(",","."))

    resumo_op = df.groupby("operador_id").agg(
        Movimentos=("palete_id","count"),
        Tempo_Medio_min=("tempo_ciclo_min","mean"),
        Avarias=("avaria","sum"),
        Taxa_Avaria_pct=("avaria","mean")
    ).round(2)
    resumo_op["Taxa_Avaria_pct"] = (resumo_op["Taxa_Avaria_pct"] * 100).round(1)
    resumo_op.columns = ["Movimentos","Tempo Médio (min)","Avarias","Taxa Avaria (%)"]
    st.subheader("Resumo por Operador")
    st.dataframe(resumo_op.style.background_gradient(cmap="Blues", subset=["Movimentos"])
                              .background_gradient(cmap="Oranges", subset=["Taxa Avaria (%)"]),
                 use_container_width=True)

    st.subheader("Registos Recentes")
    cols_show = ["data","turno","operador_id","tipo_movimento","produto",
                 "zona_origem","zona_destino","tempo_ciclo_min","avaria"]
    st.dataframe(df[cols_show].tail(50).sort_values("data", ascending=False),
                 use_container_width=True, hide_index=True)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("---")
st.markdown("""
<div style="text-align:center; color:#4A6FA5; font-size:0.8rem; padding:0.5rem 0 1rem;">
    🏭 Schnellecke Logistics · Vila Nova de Famalicão · 2024<br>
    Dashboard desenvolvido com <strong>Python + Streamlit + Plotly</strong>
</div>
""", unsafe_allow_html=True)

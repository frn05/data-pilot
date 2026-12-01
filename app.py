import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.data import load_sales
from src.metrics import (
    get_summary,
    get_monthly_revenue,
    get_revenue_by_city,
    get_revenue_per_customer,
    get_cancellation_rate,
)
from src.agent import ask_data_pilot

st.set_page_config(
    page_title="Data Pilot | Sales Intelligence",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -------------------------------------------------------------------
# Design system
# -------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@500;600;700;800&display=swap');

    :root {
        --bg: #0b1220;
        --panel: #111c2e;
        --panel-2: #152238;
        --line: rgba(148, 163, 184, .15);
        --muted: #91a0b7;
        --text: #edf3fb;
        --teal: #2dd4bf;
        --blue: #60a5fa;
    }
    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
          radial-gradient(ellipse at 15% 0%, rgba(45,212,191,.09), transparent 32%),
          radial-gradient(ellipse at 95% 10%, rgba(96,165,250,.08), transparent 28%),
          var(--bg);
        color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(11,18,32,.72); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #101b2d 0%, #0d1727 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] > div { padding-top: 1.4rem; }
    .block-container { padding-top: 2.1rem; padding-bottom: 3rem; max-width: 1500px; }
    h1, h2, h3 { font-family: 'Manrope', sans-serif !important; color: var(--text) !important; }
    h1 { letter-spacing: -1.2px; }
    p, label, span { color: inherit; }
    .eyebrow {
        color: var(--teal); font-size: .72rem; font-weight: 700;
        letter-spacing: .15em; text-transform: uppercase; margin-bottom: .45rem;
    }
    .main-title { font-family: 'Manrope',sans-serif; font-size: 2.15rem; font-weight: 800;
        letter-spacing: -1.3px; color: #f4f8ff; margin: 0; }
    .subtitle { color: var(--muted); font-size: .95rem; margin-top: .35rem; }
    .top-pill {
        display:inline-flex; align-items:center; gap:.45rem; padding:.42rem .72rem;
        border:1px solid rgba(45,212,191,.25); border-radius:999px;
        background:rgba(45,212,191,.08); color:#7ce8d9; font-size:.75rem; font-weight:700;
    }
    .section-heading { font-family:'Manrope',sans-serif; font-size:1.08rem; font-weight:700;
        color:#eaf1fb; margin:.25rem 0 .15rem 0; }
    .section-caption { color:var(--muted); font-size:.82rem; margin-bottom:.9rem; }
    .kpi-card {
        background: linear-gradient(145deg, rgba(22,36,57,.98), rgba(15,27,44,.98));
        border:1px solid var(--line); border-radius:16px; padding:17px 19px 16px 19px;
        min-height:126px; box-shadow:0 8px 24px rgba(0,0,0,.12);
    }
    .kpi-label { color:#9aabc2; font-size:.78rem; font-weight:600; margin-bottom:12px; }
    .kpi-value { color:#f4f8ff; font-family:'Manrope',sans-serif; font-size:1.72rem;
        line-height:1.1; font-weight:800; letter-spacing:-.7px; }
    .kpi-foot { color:#71839c; font-size:.72rem; margin-top:9px; }
    .panel {
        background:rgba(17,28,46,.82); border:1px solid var(--line);
        border-radius:16px; padding:18px 20px 12px 20px;
    }
    .sidebar-brand { font-family:'Manrope',sans-serif; font-size:1.25rem; font-weight:800;
        color:#f3f7ff; letter-spacing:-.5px; }
    .sidebar-sub { color:#8394ad; font-size:.78rem; margin-top:.2rem; margin-bottom:1.2rem; }
    div[data-testid="stSelectbox"] label, div[data-testid="stDateInput"] label {
        color:#b6c4d8; font-size:.8rem; font-weight:600;
    }
    .stTabs [data-baseweb="tab-list"] { gap: .55rem; border-bottom:1px solid var(--line); }
    .stTabs [data-baseweb="tab"] { color:#9aabc2; padding: .65rem 1rem; }
    .stTabs [aria-selected="true"] { color:#5eead4 !important; }
    div[data-testid="stChatMessage"] {
        background:rgba(17,28,46,.78); border:1px solid var(--line); border-radius:14px;
        padding: .8rem 1rem; margin-bottom:.7rem;
    }
    .stButton button {
        border-radius:10px; border:1px solid rgba(45,212,191,.35);
        background:rgba(45,212,191,.1); color:#9af0e4; font-weight:700;
    }
    .stButton button:hover { border-color:var(--teal); color:white; }
    [data-testid="stMetric"] { background:transparent; }
    hr { border-color:var(--line); }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data
def get_data():
    return load_sales()

def brl(value):
    return ("R$ " + f"{value:,.2f}").replace(",", "X").replace(".", ",").replace("X", ".")

def number(value):
    return f"{int(value):,}".replace(",", ".")

try:
    df = get_data()
except Exception as exc:
    st.error(f"Não foi possível carregar os dados: {exc}")
    st.stop()

# Sidebar / global filters
with st.sidebar:
    st.markdown('<div class="sidebar-brand">✈ Data Pilot</div>', unsafe_allow_html=True)
    st.markdown('<div class="sidebar-sub">SALES INTELLIGENCE WORKSPACE</div>', unsafe_allow_html=True)
    st.markdown("---")
    st.markdown("**Filtros da análise**")
    categories = ["Todas"] + sorted(df["category"].dropna().astype(str).unique().tolist())
    selected_category = st.selectbox("Categoria", categories, index=0)
    min_date = df["order_date"].min().date()
    max_date = df["order_date"].max().date()
    selected_dates = st.date_input(
        "Período",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
        format="DD/MM/YYYY",
    )
    st.markdown("---")
    st.markdown(
        '<div style="color:#8293ab;font-size:.75rem;line-height:1.6">'
        'Os indicadores são calculados em Python.<br>Fonte: <b>data/sales.csv</b>'
        '</div>',
        unsafe_allow_html=True,
    )

filtered = df.copy()
if selected_category != "Todas":
    filtered = filtered[filtered["category"] == selected_category]
if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered = filtered[
        (filtered["order_date"].dt.date >= start_date)
        & (filtered["order_date"].dt.date <= end_date)
    ]

summary = get_summary(filtered)
monthly = get_monthly_revenue(filtered)
cities = get_revenue_by_city(filtered, limit=5)
completed = filtered[filtered["status"] == "completed"].copy()
cancelled_count = int(filtered.loc[filtered["status"] == "cancelled", "order_id"].nunique())
total_orders = int(filtered["order_id"].nunique())
completed_count = summary["orders"]
cancellation_rate = get_cancellation_rate(filtered)
avg_customer = get_revenue_per_customer(filtered)

# Header
header_left, header_right = st.columns([3.4, 1])
with header_left:
    st.markdown('<div class="eyebrow">VISÃO EXECUTIVA · VENDAS</div>', unsafe_allow_html=True)
    st.markdown('<div class="main-title">Sales performance</div>', unsafe_allow_html=True)
    st.markdown('<div class="subtitle">Acompanhe receita, pedidos e comportamento comercial em um só lugar.</div>', unsafe_allow_html=True)
with header_right:
    st.markdown(
        '<div style="text-align:right;padding-top:1.1rem">'
        '<span class="top-pill">● DADOS PROCESSADOS</span></div>',
        unsafe_allow_html=True,
    )

st.write("")
tab_dashboard, tab_chat = st.tabs(["  ◫  Dashboard  ", "  ✧  Data assistant  "])

with tab_dashboard:
    st.markdown('<div class="section-heading">Indicadores-chave</div>', unsafe_allow_html=True)
    st.markdown('<div class="section-caption">Resultados do período e dos filtros selecionados · pedidos concluídos, exceto cancelamentos</div>', unsafe_allow_html=True)

    k1, k2, k3, k4 = st.columns(4)
    cards = [
        (k1, "RECEITA TOTAL", brl(summary["revenue"]), "Valor vendido em pedidos concluídos"),
        (k2, "PEDIDOS CONCLUÍDOS", number(summary["orders"]), "Volume de pedidos finalizados"),
        (k3, "TICKET MÉDIO", brl(summary["average_ticket"]), "Receita ÷ pedidos concluídos"),
        (k4, "CLIENTES ÚNICOS", number(summary["unique_customers"]), "Clientes com compra concluída"),
    ]
    for col, label, value, foot in cards:
        with col:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">{label}</div>'
                f'<div class="kpi-value">{value}</div><div class="kpi-foot">{foot}</div></div>',
                unsafe_allow_html=True,
            )

    st.write("")
    chart_left, chart_right = st.columns([1.65, 1])
    with chart_left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">Evolução da receita</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Receita mensal · somente pedidos concluídos</div>', unsafe_allow_html=True)
        if monthly.empty:
            st.info("Não há pedidos concluídos no período selecionado.")
        else:
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=monthly["month"], y=monthly["revenue"],
                mode="lines+markers", name="Receita",
                line=dict(color="#2dd4bf", width=3, shape="spline"),
                marker=dict(size=7, color="#2dd4bf", line=dict(color="#102033", width=2)),
                fill="tozeroy", fillcolor="rgba(45,212,191,.10)",
                hovertemplate="%{x}<br>Receita: R$ %{y:,.2f}<extra></extra>",
            ))
            fig.update_layout(
                height=330, margin=dict(l=8,r=8,t=10,b=8),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#9aabc2", family="DM Sans"),
                xaxis=dict(title=None, showgrid=False, linecolor="rgba(148,163,184,.15)"),
                yaxis=dict(title=None, gridcolor="rgba(148,163,184,.10)", zeroline=False,
                           tickprefix="R$ ", tickformat=",.0f"),
                showlegend=False,
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with chart_right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">Mix por categoria</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Participação na receita concluída</div>', unsafe_allow_html=True)
        category_mix = completed.groupby("category", as_index=False)["revenue"].sum()
        if category_mix.empty or category_mix["revenue"].sum() == 0:
            st.info("Sem receita por categoria para exibir.")
        else:
            fig_mix = px.pie(category_mix, values="revenue", names="category", hole=.72)
            fig_mix.update_traces(
                textinfo="percent", textposition="inside",
                marker=dict(line=dict(color="#111c2e", width=3)),
                hovertemplate="%{label}<br>R$ %{value:,.2f}<extra></extra>",
            )
            fig_mix.update_layout(
                height=330, margin=dict(l=0,r=0,t=10,b=0),
                paper_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#b7c5d8", family="DM Sans"),
                legend=dict(orientation="h", y=-.12, x=.5, xanchor="center",
                            font=dict(size=10, color="#9aabc2")),
            )
            st.plotly_chart(fig_mix, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    lower_left, lower_right = st.columns([1.25, 1])
    with lower_left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">Top 5 cidades</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Ranking por receita de pedidos concluídos</div>', unsafe_allow_html=True)
        if cities.empty:
            st.info("Sem dados de cidade disponíveis.")
        else:
            city_fig = px.bar(
                cities.sort_values("revenue", ascending=True),
                x="revenue", y="city", orientation="h",
                text="revenue",
            )
            city_fig.update_traces(
                marker_color="#60a5fa",
                texttemplate="R$ %{x:,.0f}",
                textposition="outside",
                cliponaxis=False,
                hovertemplate="%{y}<br>Receita: R$ %{x:,.2f}<extra></extra>",
            )
            city_fig.update_layout(
                height=285, margin=dict(l=5,r=65,t=8,b=8),
                paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                font=dict(color="#9aabc2", family="DM Sans"),
                xaxis=dict(title=None, showgrid=True, gridcolor="rgba(148,163,184,.10)",
                           showticklabels=False, zeroline=False),
                yaxis=dict(title=None, showgrid=False),
                showlegend=False,
            )
            st.plotly_chart(city_fig, use_container_width=True, config={"displayModeBar": False})
        st.markdown('</div>', unsafe_allow_html=True)

    with lower_right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">Saúde dos pedidos</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Visão operacional do período selecionado</div>', unsafe_allow_html=True)
        op1, op2 = st.columns(2)
        op1.metric("Cancelados", number(cancelled_count))
        op2.metric("Taxa de cancelamento", f"{cancellation_rate:.1f}%")
        st.markdown("<hr>", unsafe_allow_html=True)
        st.metric("Receita média por cliente", brl(avg_customer))
        st.caption(f"{number(total_orders)} pedidos únicos no período · {number(completed_count)} concluídos")
        st.markdown('</div>', unsafe_allow_html=True)

    st.write("")
    with st.expander("Visualizar dados tratados"):
        display_df = filtered.copy()
        display_df["order_date"] = display_df["order_date"].dt.strftime("%d/%m/%Y")
        st.dataframe(display_df, use_container_width=True, hide_index=True)

with tab_chat:
    st.markdown('<div class="section-heading">Converse com seus dados</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Faça perguntas em linguagem natural. O assistente seleciona ferramentas Python; '
        'os cálculos não são feitos pela IA.</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div style="background:rgba(45,212,191,.07);border:1px solid rgba(45,212,191,.18);'
        'border-radius:12px;padding:12px 15px;color:#9eb4c9;font-size:.84rem;margin-bottom:1rem">'
        '<b style="color:#7ce8d9">Sugestões:</b> Qual foi a receita total? · Quais cidades mais venderam? · '
        'Qual a taxa de cancelamento? · Resuma as vendas entre duas datas.</div>',
        unsafe_allow_html=True,
    )
    if "messages" not in st.session_state:
        st.session_state.messages = []
    chat_col, info_col = st.columns([2.2, 1])
    with chat_col:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])
        prompt = st.chat_input("Pergunte algo sobre os dados filtrados...")
        if prompt:
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)
            with st.chat_message("assistant"):
                with st.spinner("Analisando os dados..."):
                    try:
                        answer = ask_data_pilot(prompt, filtered)
                    except Exception as exc:
                        answer = (
                            f"Não consegui consultar o modelo: {exc}\n\n"
                            "Confira a chave e o modelo configurados no arquivo `.env`."
                        )
                    st.markdown(answer)
            st.session_state.messages.append({"role": "assistant", "content": answer})
    with info_col:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">Contexto atual</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Filtros aplicados à conversa</div>', unsafe_allow_html=True)
        st.write(f"**Categoria:** {selected_category}")
        if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
            st.write(f"**Período:** {start_date.strftime('%d/%m/%Y')} a {end_date.strftime('%d/%m/%Y')}")
        st.write(f"**Pedidos no conjunto:** {number(total_orders)}")
        st.write(f"**Pedidos concluídos:** {number(completed_count)}")
        if st.button("Limpar conversa", use_container_width=True):
            st.session_state.messages = []
            st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

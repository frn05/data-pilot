import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path
from src.data import load_sales
from src.metrics import (
    get_summary, get_monthly_revenue, get_revenue_by_city,
    get_revenue_per_customer, get_cancellation_rate
)
from src.agent import ask_data_pilot

st.set_page_config(page_title="Data Pilot", page_icon="✈️", layout="wide")
st.title("✈️ Data Pilot")
st.caption("Explore vendas com indicadores calculados em Python e explicados por IA.")

@st.cache_data
def get_data():
    return load_sales()

try:
    df = get_data()
except Exception as exc:
    st.error(f"Não foi possível carregar os dados: {exc}")
    st.stop()

categories = ["Todas"] + sorted(df["category"].dropna().astype(str).unique().tolist())
selected_category = st.sidebar.selectbox("Categoria", categories)
filtered = df if selected_category == "Todas" else df[df["category"] == selected_category]

st.sidebar.markdown("---")
st.sidebar.caption("Fonte: data/sales.csv (arquivo de demonstração; substitua pelo seu dataset).")

tab_dashboard, tab_chat = st.tabs(["📊 Painel", "💬 Converse com os dados"])

with tab_dashboard:
    st.subheader("Visão geral")
    summary = get_summary(filtered)
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Receita total", f"R$ {summary['revenue']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    c2.metric("Pedidos concluídos", f"{summary['orders']:,}".replace(",", "."))
    c3.metric("Ticket médio", f"R$ {summary['average_ticket']:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
    c4.metric("Clientes únicos", f"{summary['unique_customers']:,}".replace(",", "."))

    monthly = get_monthly_revenue(filtered)
    st.subheader("Receita por mês")
    if monthly.empty:
        st.info("Não há pedidos concluídos para os filtros selecionados.")
    else:
        fig = px.bar(monthly, x="month", y="revenue", markers=True,
                     labels={"month": "Mês", "revenue": "Receita (R$)"},
                     title="Receita mensal — pedidos concluídos")
        fig.update_layout(xaxis_title=None, yaxis_title="Receita (R$)")
        st.plotly_chart(fig, use_container_width=True)

    left, right = st.columns(2)
    with left:
        st.subheader("Top 5 cidades")
        cities = get_revenue_by_city(filtered, limit=5)
        if not cities.empty:
            fig_city = px.bar(cities, x="city", y="revenue", labels={"city":"Cidade","revenue":"Receita (R$)"})
            st.plotly_chart(fig_city, use_container_width=True)
        else:
            st.info("Sem dados de cidade disponíveis.")
    with right:
        st.subheader("Indicadores complementares")
        st.metric("Receita média por cliente", f"R$ {get_revenue_per_customer(filtered):,.2f}".replace(",", "X").replace(".", ",").replace("X", "."))
        st.metric("Taxa de cancelamento", f"{get_cancellation_rate(filtered):.1f}%")

with tab_chat:
    st.subheader("Pergunte sobre suas vendas")
    st.write("Exemplos: *Qual foi a receita total?* · *Quais cidades mais venderam?* · *Qual a taxa de cancelamento?*")
    if "messages" not in st.session_state:
        st.session_state.messages = []
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    prompt = st.chat_input("Digite sua pergunta...")
    if prompt:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        with st.chat_message("assistant"):
            with st.spinner("Consultando os dados..."):
                try:
                    answer = ask_data_pilot(prompt, filtered)
                except Exception as exc:
                    answer = f"Não consegui consultar o modelo: {exc}\n\nConfira sua chave e o modelo no arquivo `.env`."
                st.markdown(answer)
        st.session_state.messages.append({"role": "assistant", "content": answer})

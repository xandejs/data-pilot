"""Camada 3: painel e chat. Rode com: streamlit run app.py"""
import plotly.express as px
import streamlit as st
from dotenv import load_dotenv

import metricas as m
from agente import ErroDoModelo, responder
from preprocess import carregar, preparar

load_dotenv()
st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")


@st.cache_data
def dados():
    preparar()
    return carregar()


def painel(df):
    st.title("📊 Painel de vendas")
    st.caption("Amostra de 30 pedidos da aula. Considera só pedidos concluídos, exceto a taxa de cancelamento.")
    escolha = st.selectbox("Categoria", ["Todas", *sorted(df["categoria"].unique())])
    recorte = m.filtrar(df, categoria=None if escolha == "Todas" else escolha)

    cartoes = [
        ("Receita total", m.reais(m.receita_total(recorte))),
        ("Pedidos", f"{m.total_pedidos(recorte):,}".replace(",", ".")),
        ("Ticket médio", m.reais(m.ticket_medio(recorte))),
        ("Produtos vendidos", f"{m.produtos_vendidos(recorte):,}".replace(",", ".")),
        ("Clientes únicos", m.clientes_unicos(recorte)),
        ("Receita por cliente", m.reais(m.receita_por_cliente(recorte))),
        ("Cancelamento", f"{m.taxa_cancelamento(recorte):.2f}%".replace(".", ",")),
        ("Receita perdida", m.reais(m.receita_perdida(recorte))),
    ]
    for inicio in range(0, len(cartoes), 3):
        for coluna, (rotulo, valor) in zip(st.columns(3), cartoes[inicio:inicio + 3]):
            coluna.metric(rotulo, valor, border=True)

    meses = px.bar(m.receita_por_mes(recorte), x="mes", y="receita", title="Receita por mês",
                   labels={"mes": "Mês", "receita": "Receita (R$)"})
    meses.update_xaxes(type="category")
    cidades = px.bar(m.top_cidades(recorte), x="receita", y="cidade", orientation="h",
                     title="5 cidades que mais vendem", labels={"cidade": "", "receita": "Receita (R$)"})
    cidades.update_yaxes(autorange="reversed")
    canais = px.bar(m.receita_por_canal(recorte), x="canal", y="receita", title="Receita por canal",
                    labels={"canal": "", "receita": "Receita (R$)"})
    produtos = px.bar(m.top_produtos(recorte), x="quantidade", y="produto", orientation="h",
                      title="5 produtos mais vendidos", labels={"produto": "", "quantidade": "Unidades"})
    produtos.update_yaxes(autorange="reversed")
    for grafico in (meses, cidades, canais, produtos):
        grafico.update_layout(separators=",.")
        st.plotly_chart(grafico)


def mostrar_calculos(chamadas):
    if not chamadas:
        st.caption("⚠️ Resposta sem cálculo: nenhuma ferramenta foi chamada.")
        return
    with st.expander("Cálculos usados"):
        for chamada in chamadas:
            st.code(f"{chamada['ferramenta']}({chamada['argumentos'] or ''})")
            st.json(chamada["resultado"])


def conversa(df):
    st.title("💬 Converse com os dados")
    st.caption("Ex.: Qual foi o ticket médio de Moda no primeiro trimestre?")
    historico = st.session_state.setdefault("historico", [])
    for item in historico:
        with st.chat_message(item["role"]):
            st.markdown(item["content"].replace("$", "\\$"))
            if item["role"] == "assistant":
                mostrar_calculos(item["chamadas"])

    pergunta = st.chat_input("Pergunte sobre as vendas")
    if not pergunta:
        return
    st.chat_message("user").markdown(pergunta)
    mensagens = [{"role": i["role"], "content": i["content"]} for i in historico]
    mensagens.append({"role": "user", "content": pergunta})
    try:
        with st.spinner("Calculando..."):
            texto, chamadas = responder(df, mensagens)
    except ErroDoModelo as erro:
        st.error(str(erro))
        return
    historico += [{"role": "user", "content": pergunta},
                  {"role": "assistant", "content": texto, "chamadas": chamadas}]
    st.rerun()


base = dados()
st.navigation([
    st.Page(lambda: painel(base), title="Painel", icon="📊", url_path="painel", default=True),
    st.Page(lambda: conversa(base), title="Conversa", icon="💬", url_path="conversa"),
]).run()

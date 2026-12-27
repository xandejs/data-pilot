"""Camada 2: uma função por pergunta de negócio. O Python calcula; a IA só explica.

Todas olham só pedidos concluídos, menos a taxa de cancelamento, que precisa de todos.
"""
import pandas as pd


def filtrar(df, categoria=None, inicio=None, fim=None):
    """Recorta por categoria e período (datas AAAA-MM-DD, inclusivas)."""
    if categoria:
        validas = {c.casefold(): c for c in df["categoria"].unique()}
        if categoria.casefold() not in validas:
            raise ValueError(f"Categoria desconhecida: {categoria}. Use uma de: {sorted(validas.values())}")
        df = df[df["categoria"] == validas[categoria.casefold()]]
    inicio = pd.to_datetime(inicio, format="%Y-%m-%d") if inicio else None
    fim = pd.to_datetime(fim, format="%Y-%m-%d") if fim else None
    if inicio is not None and fim is not None and inicio > fim:
        raise ValueError("A data inicial é posterior à data final.")
    if inicio is not None:
        df = df[df["data"] >= inicio]
    if fim is not None:
        df = df[df["data"] <= fim]
    return df


def concluidos(df):
    return df[df["status"] == "concluido"]


def receita_total(df):
    return round(float(concluidos(df)["receita"].sum()), 2)


def total_pedidos(df):
    return int(concluidos(df)["pedido_id"].nunique())


def ticket_medio(df):
    pedidos = total_pedidos(df)
    return round(receita_total(df) / pedidos, 2) if pedidos else 0.0


def clientes_unicos(df):
    return int(concluidos(df)["cliente_id"].nunique())


def receita_por_cliente(df):
    clientes = clientes_unicos(df)
    return round(receita_total(df) / clientes, 2) if clientes else 0.0


def taxa_cancelamento(df):
    """Percentual de pedidos cancelados sobre todos os pedidos (de qualquer status)."""
    if df.empty:
        return 0.0
    return round(float((df["status"] == "cancelado").mean() * 100), 2)


def receita_por_mes(df):
    base = concluidos(df)
    return (base.groupby(base["data"].dt.strftime("%Y-%m"))["receita"].sum()
            .round(2).rename_axis("mes").reset_index())


def top_cidades(df, n=5):
    return (concluidos(df).groupby("cidade")["receita"].sum().round(2)
            .sort_values(ascending=False).head(n).reset_index())


def reais(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")

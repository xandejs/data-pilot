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


def pedidos_concluidos(df):
    return df[df["status"] == "concluido"].copy()


def receita_total(df):
    return round(float(pedidos_concluidos(df)["receita"].sum()), 2)


def total_pedidos(df):
    return int(pedidos_concluidos(df)["pedido_id"].nunique())


def produtos_vendidos(df):
    """Unidades vendidas: soma as quantidades, não conta pedidos."""
    return int(pedidos_concluidos(df)["quantidade"].sum())


def ticket_medio(df):
    pedidos = total_pedidos(df)
    return round(receita_total(df) / pedidos, 2) if pedidos else 0.0


def clientes_unicos(df):
    return int(pedidos_concluidos(df)["cliente_id"].nunique())


def receita_por_cliente(df):
    clientes = clientes_unicos(df)
    return round(receita_total(df) / clientes, 2) if clientes else 0.0


def taxa_cancelamento(df):
    """Percentual de pedidos cancelados sobre todos os pedidos (de qualquer status)."""
    total = df["pedido_id"].nunique()
    cancelados = df.loc[df["status"] == "cancelado", "pedido_id"].nunique()
    return round(cancelados / total * 100, 2) if total else 0.0


def receita_por_mes(df):
    base = pedidos_concluidos(df)
    base = base[base["data"].notna()]  # venda sem data válida não entra em nenhum mês
    return (base.groupby("mes")["receita"].sum()
            .round(2).rename_axis("mes").reset_index())


def top_cidades(df, n=5):
    return (pedidos_concluidos(df).groupby("cidade")["receita"].sum().round(2)
            .sort_values(ascending=False).head(n).reset_index())


def receita_perdida(df):
    """Quanto somavam os pedidos cancelados."""
    return round(float(df.loc[df["status"] == "cancelado", "receita"].sum()), 2)


def receita_por_canal(df):
    return (pedidos_concluidos(df).groupby("canal")["receita"].sum().round(2)
            .sort_values(ascending=False).reset_index())


def top_produtos(df, n=5):
    """Produtos com mais unidades vendidas."""
    return (pedidos_concluidos(df).groupby("produto")["quantidade"].sum().astype(int)
            .sort_values(ascending=False, kind="stable").head(n).reset_index())


def reais(valor):
    return "R$ " + f"{valor:,.2f}".replace(",", "_").replace(".", ",").replace("_", ".")

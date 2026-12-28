"""Camada 4: o que o modelo pode chamar, e como executar pelo nome."""
import json

import metricas as m

FILTROS = {
    "categoria": {"type": "string", "description": "Categoria de produto. Omita para todas."},
    "inicio": {"type": "string", "description": "Primeiro dia do período, AAAA-MM-DD. Omita se não houver."},
    "fim": {"type": "string", "description": "Último dia do período, AAAA-MM-DD. Omita se não houver."},
}


def _dinheiro(funcao):
    return lambda df: {"valor": m.reais(funcao(df))}


def _cidades(df, quantidade=5):
    tabela = m.top_cidades(df, max(1, min(int(quantidade), 50)))
    return {"ranking": [{"cidade": c, "receita": m.reais(r)} for c, r in tabela.itertuples(index=False)]}

def _resumo(df):
    return {
        "receita_total": m.reais(m.receita_total(df)),
        "total_pedidos": m.total_pedidos(df),
        "ticket_medio": m.reais(m.ticket_medio(df)),
        "produtos_vendidos": m.produtos_vendidos(df),
        "clientes_unicos": m.clientes_unicos(df),
        "taxa_cancelamento": f"{m.taxa_cancelamento(df):.2f}%".replace(".", ","),
    }

def _canais(df):
    return {"canais": [{"canal": c, "receita": m.reais(r)}
                       for c, r in m.receita_por_canal(df).itertuples(index=False)]}


def _produtos(df, quantidade=5):
    tabela = m.top_produtos(df, max(1, min(int(quantidade), 50)))
    return {"ranking": [{"produto": p, "unidades": int(u)} for p, u in tabela.itertuples(index=False)]}


def _meses(df):
    return {"meses": [{"mes": mes, "receita": m.reais(r)}
                      for mes, r in m.receita_por_mes(df).itertuples(index=False)]}


# nome: (descrição, função, parâmetros extras)
REGISTRO = {
    "resumo_geral": ("Vários indicadores de uma vez. Use só quando pedirem resumo ou visão geral das vendas.",
                     _resumo, {}),
    "receita_total": ("Soma, em reais, de quanto se faturou/vendeu.", _dinheiro(m.receita_total), {}),
    "total_pedidos": ("Quantidade de pedidos (vendas) concluídos.",
                      lambda df: {"valor": m.total_pedidos(df)}, {}),
    "produtos_vendidos": ("Quantas UNIDADES de produtos saíram. Não é o número de pedidos.",
                          lambda df: {"valor": m.produtos_vendidos(df)}, {}),
    "ticket_medio": ("Valor médio POR PEDIDO (receita / pedidos). Não é por cliente.",
                     _dinheiro(m.ticket_medio), {}),
    "clientes_unicos": ("Quantos clientes diferentes compraram.",
                        lambda df: {"valor": m.clientes_unicos(df)}, {}),
    "receita_por_cliente": ("Valor médio gasto POR CLIENTE (receita / clientes). Não é por pedido.",
                            _dinheiro(m.receita_por_cliente), {}),
    "taxa_cancelamento": ("Percentual de pedidos cancelados.",
                          lambda df: {"valor": f"{m.taxa_cancelamento(df):.2f}%".replace(".", ",")}, {}),
    "top_cidades": ("Ranking das cidades que mais vendem, por receita.", _cidades,
                    {"quantidade": {"type": "integer", "description": "Quantas cidades. Padrão: 5."}}),
    "receita_perdida": ("Valor em reais dos pedidos CANCELADOS: quanto se deixou de faturar.",
                        _dinheiro(m.receita_perdida), {}),
    "receita_por_canal": ("Receita de cada canal de venda (site, aplicativo, marketplace, loja física).",
                          _canais, {}),
    "top_produtos": ("Ranking dos produtos mais vendidos, em unidades.", _produtos,
                     {"quantidade": {"type": "integer", "description": "Quantos produtos. Padrão: 5."}}),
    "receita_por_mes": ("Receita de cada mês, para evolução, comparação e melhor ou pior mês.", _meses, {}),
}

ESQUEMAS = [
    {"type": "function", "function": {
        "name": nome,
        "description": descricao,
        "parameters": {"type": "object", "properties": {**FILTROS, **extras}, "additionalProperties": False},
    }}
    for nome, (descricao, _, extras) in REGISTRO.items()
]


def executar(df, nome, argumentos):
    """Roda a ferramenta pedida. Erros voltam como texto para o modelo poder se corrigir."""
    if nome not in REGISTRO:
        return {"erro": f"Ferramenta inexistente: {nome}"}
    _, funcao, extras = REGISTRO[nome]
    try:
        args = json.loads(argumentos or "{}") or {}
        filtros = {k: args.pop(k) for k in list(args) if k in FILTROS}
        desconhecidos = set(args) - set(extras)
        if desconhecidos:
            return {"erro": f"Parâmetros desconhecidos: {sorted(desconhecidos)}"}
        recorte = m.filtrar(df, **filtros)
        if recorte.empty:
            return {"erro": "Não há pedidos nesse recorte.", "filtros": filtros}
        return {**funcao(recorte, **args), "filtros": filtros}
    except (ValueError, TypeError, AttributeError) as erro:
        return {"erro": str(erro)}

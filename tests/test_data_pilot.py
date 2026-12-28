import json

import pandas as pd
import pytest

import metricas as m
from agente import ErroDoModelo, responder
from ferramentas import ESQUEMAS, executar
from preprocess import carregar, limpar, preparar


@pytest.fixture
def df():
    cru = pd.DataFrame({
        "pedido_id": ["1", "1", "2", "3", "4"],
        "data": ["2026-01-05", "2026-01-05", "2026-02-10", "2026-02-11", "2026-03-31"],
        "cliente_id": ["a", "a", "a", "b", "c"],
        "cidade": ["Natal", "Natal", "Recife", "Recife", "Natal"],
        "categoria": ["Casa", "Casa", "Moda", "Casa", "Casa"],
        "produto": list("xxyzw"),
        "canal": ["site", "site", "aplicativo", "site", "aplicativo"],
        "quantidade": [2, 2, 1, 1, 1],
        "preco_unitario": [10.5, 10.5, 30.0, 100.0, 50.0],
        "status": ["CONCLUÍDO", "CONCLUÍDO", " concluido ", "Cancelado", "Pendente"],
    })
    return limpar(cru)


def test_metricas_na_mao(df):
    assert len(df) == 4
    assert m.receita_total(df) == 51.0
    assert m.total_pedidos(df) == 2
    assert m.produtos_vendidos(df) == 3
    assert m.ticket_medio(df) == 25.5
    assert m.clientes_unicos(df) == 1
    assert m.receita_por_cliente(df) == 51.0
    assert m.taxa_cancelamento(df) == 25.0
    assert m.reais(1234567.5) == "R$ 1.234.567,50"


def test_metricas_novas(df):
    assert m.receita_perdida(df) == 100.0
    assert m.receita_por_canal(df).values.tolist() == [["aplicativo", 30.0], ["site", 21.0]]
    assert m.top_produtos(df).values.tolist() == [["x", 2], ["y", 1]]


def test_periodo_inclusivo_e_vazio(df):
    assert m.receita_total(m.filtrar(df, inicio="2026-02-10", fim="2026-02-10")) == 30.0
    assert m.ticket_medio(df.iloc[0:0]) == 0.0


@pytest.mark.parametrize("nome,args", [
    ("nao_existe", "{}"), ("receita_total", "{quebrado"), ("receita_total", "[1]"),
    ("receita_total", '{"categoria": "Carros"}'), ("receita_total", '{"inicio": "10/02/2026"}'),
    ("receita_total", '{"cidade": "Natal"}'),
    ("receita_total", '{"inicio": "2026-03-01", "fim": "2026-01-01"}'),
])
def test_argumentos_ruins_viram_erro(df, nome, args):
    assert "erro" in executar(df, nome, args)


def test_toda_ferramenta_executa(df):
    for esquema in ESQUEMAS:
        assert "erro" not in executar(df, esquema["function"]["name"], "{}")


def test_ciclo_do_agente_com_modelo_simulado(df):
    def modelo(mensagens):
        if mensagens[-1]["role"] != "tool":
            return {"role": "assistant", "tool_calls": [{"id": "c1", "type": "function", "function": {
                "name": "receita_total", "arguments": '{"categoria": "casa"}'}}]}
        return {"content": json.loads(mensagens[-1]["content"])["valor"]}

    texto, chamadas = responder(df, [{"role": "user", "content": "?"}], modelo)
    assert texto == "R$ 21,00"
    assert chamadas[0]["ferramenta"] == "receita_total"


def test_resposta_vazia(df):
    with pytest.raises(ErroDoModelo):
        responder(df, [], lambda _: {"content": ""})


def test_salvar_e_ler_preserva_valores(tmp_path):
    destino = tmp_path / "limpo.csv"
    original = preparar(destino=destino)
    lido = carregar(destino)
    assert m.receita_total(lido) == m.receita_total(original)
    assert len(lido) == len(original) == 29


def test_linhas_no_formato_da_aula(tmp_path):
    cru = tmp_path / "sales.csv"
    cru.write_text(
        "pedido_id,data,produto,categoria,cliente_id,cidade,canal,quantidade,preco_unitario,status\n"
        "PED-0001,2025-02-25,Luminária Smart,Casa Inteligente,CLI-058,São Paulo,site,4,189.9,CONCLUIDO\n"
        "PED-0002,2025-12-27,Mochila Urban,Utilidades,CLI-016,São Paulo,marketplace,3,224.91, concluido\n"
        "PED-0017,data-invalida,Suporte para Notebook,Utilidades,CLI-085,Belo Horizonte,marketplace,5,146.9,cancelado\n",
        encoding="utf-8")
    df = preparar(origem=cru, destino=tmp_path / "limpo.csv")
    assert list(df["pedido_id"]) == ["PED-0001", "PED-0002", "PED-0017"]
    assert df["data"].isna().sum() == 1
    assert list(m.receita_por_mes(df)["mes"]) == ["2025-02", "2025-12"]
    assert m.receita_total(df) == 1434.33

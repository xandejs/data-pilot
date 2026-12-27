"""Conversa com o modelo pelo OpenRouter, sem framework de agentes."""
import json
import os

import requests

from ferramentas import ESQUEMAS, executar

URL = "https://openrouter.ai/api/v1/chat/completions"
MAX_RODADAS = 4


class ErroDoModelo(Exception):
    pass


def instrucoes(df):
    return (
        "Você responde em português sobre as vendas de uma loja. "
        "Todo número deve vir de uma ferramenta: nunca calcule, some ou estime por conta própria. "
        "Copie os valores exatamente como a ferramenta devolver. "
        "Se nenhuma ferramenta responder à pergunta, diga que não tem esse cálculo. "
        f"Os dados vão de {df['data'].min():%Y-%m-%d} a {df['data'].max():%Y-%m-%d}. "
        f"Categorias: {', '.join(sorted(df['categoria'].unique()))}."
    )


def chamar_modelo(mensagens):
    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise ErroDoModelo("Falta a OPENROUTER_API_KEY no arquivo .env.")
    try:
        resposta = requests.post(
            URL,
            headers={"Authorization": f"Bearer {chave}"},
            json={"model": os.getenv("OPENROUTER_MODEL") or "openrouter/free",
                  "messages": mensagens, "tools": ESQUEMAS},
            timeout=60,
        )
        resposta.raise_for_status()
        return resposta.json()["choices"][0]["message"]
    except requests.HTTPError as erro:
        codigo = erro.response.status_code
        dica = {401: "chave inválida", 429: "limite de uso atingido, tente daqui a pouco"}.get(
            codigo, "tente de novo")
        raise ErroDoModelo(f"OpenRouter respondeu {codigo}: {dica}.") from erro
    except (requests.RequestException, KeyError, IndexError, ValueError) as erro:
        raise ErroDoModelo("O modelo não respondeu direito. Tente de novo.") from erro


def responder(df, historico, modelo=chamar_modelo):
    """Devolve (texto, chamadas). `historico` é a lista de mensagens user/assistant."""
    mensagens = [{"role": "system", "content": instrucoes(df)}, *historico]
    chamadas = []
    for _ in range(MAX_RODADAS):
        mensagem = modelo(mensagens)
        pedidos = mensagem.get("tool_calls")
        if not pedidos:
            if not mensagem.get("content"):
                raise ErroDoModelo("O modelo devolveu uma resposta vazia. Tente de novo.")
            return mensagem["content"], chamadas
        mensagens.append(mensagem)
        for pedido in pedidos:
            nome = pedido["function"]["name"]
            argumentos = pedido["function"].get("arguments")
            resultado = executar(df, nome, argumentos)
            chamadas.append({"ferramenta": nome, "argumentos": argumentos, "resultado": resultado})
            mensagens.append({"role": "tool", "tool_call_id": pedido["id"],
                              "content": json.dumps(resultado, ensure_ascii=False)})
    raise ErroDoModelo("O modelo não concluiu a resposta. Reformule a pergunta.")

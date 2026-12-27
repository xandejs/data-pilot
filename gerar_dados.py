"""Gera data/sales.csv: vendas FICTÍCIAS, com sujeira proposital para o preparo limpar."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path

# Mesmas colunas e categorias do sales.csv mostrado na aula; os valores são inventados.
PRODUTOS = {
    "Eletrônicos": [("Notebook Pulse 14", 3299.90)],
    "Móveis": [("Cadeira Ergo", 1199.90), ("Mesa Office", 869.90)],
    "Acessórios": [("Headset Cloud", 259.90), ("Mouse Precision", 149.90), ("Webcam Full HD", 199.90),
                   ("Teclado Mecânico Pro", 349.90)],
    "Utilidades": [("Mochila Urban", 229.90), ("Suporte para Notebook", 139.90)],
    "Casa Inteligente": [("Luminária Smart", 179.90), ("Smart Speaker Mini", 409.90)],
}
CIDADES = ["São Paulo", "Rio de Janeiro", "Belo Horizonte", "Curitiba", "Salvador", "Recife", "Fortaleza", "Brasília"]
PESOS_CIDADES = [24, 16, 13, 11, 11, 10, 8, 7]
CANAIS = ["site", "aplicativo", "marketplace", "loja física"]
STATUS = {
    "Concluido": ["Concluido", "concluido", "CONCLUIDO", " concluido"],
    "Cancelado": ["Cancelado", "cancelado", "CANCELADO"],
    "Pendente": ["Pendente", "pendente"],
}


def gerar(caminho="data/sales.csv", pedidos=1200, semente=42):
    sorteio = random.Random(semente)
    linhas = []
    for numero in range(1, pedidos + 1):
        categoria = sorteio.choice(list(PRODUTOS))
        produto, preco = sorteio.choice(PRODUTOS[categoria])
        dia = date(2025, 1, 1) + timedelta(days=sorteio.randrange(365))
        status = sorteio.choices(list(STATUS), weights=[84, 10, 6])[0]
        linhas.append({
            "pedido_id": f"PED-{numero:04d}",
            "data": "data-invalida" if numero % 97 == 0 else dia.isoformat(),
            "produto": produto,
            "categoria": categoria,
            "cliente_id": f"CLI-{sorteio.randrange(1, 91):03d}",
            "cidade": sorteio.choices(CIDADES, weights=PESOS_CIDADES)[0],
            "canal": sorteio.choice(CANAIS),
            "quantidade": sorteio.randrange(1, 6),
            "preco_unitario": round(preco, 2),
            "status": sorteio.choice(STATUS[status]),
        })
    linhas += sorteio.sample(linhas, 35)  # duplicatas propositais
    sorteio.shuffle(linhas)
    Path(caminho).parent.mkdir(parents=True, exist_ok=True)
    with open(caminho, "w", newline="", encoding="utf-8") as arquivo:
        escritor = csv.DictWriter(arquivo, fieldnames=linhas[0].keys())
        escritor.writeheader()
        escritor.writerows(linhas)


if __name__ == "__main__":
    gerar()

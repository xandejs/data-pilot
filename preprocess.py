"""Camada 1: extração, transformação e carga, seguindo os passos da aula."""
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).parent
CRU = RAIZ / "data" / "sales.csv"
LIMPO = RAIZ / "data_processed" / "sales_clean.csv"
FORMATO = {"sep": ";", "decimal": ",", "encoding": "utf-8"}


def limpar(cru):
    df = cru.copy()
    # Datas inválidas viram nulo (NaT); a venda continua na base.
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["mes"] = df["data"].dt.to_period("M").astype(str)
    df["status"] = df["status"].str.strip().str.lower()
    # Um passo além da aula: "concluído" com acento conta como "concluido".
    df["status"] = df["status"].str.replace("í", "i")
    df = df.drop_duplicates()
    # Sem quantidade ou preço não há como calcular a receita.
    df = df.dropna(subset=["quantidade", "preco_unitario"]).copy()
    df["receita"] = df["quantidade"] * df["preco_unitario"]
    return df.reset_index(drop=True)


def preparar(origem=CRU, destino=LIMPO):
    df = limpar(pd.read_csv(origem))
    Path(destino).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(destino, index=False, **FORMATO)
    return df


def carregar(caminho=LIMPO):
    if not Path(caminho).exists():
        preparar(destino=caminho)
    return pd.read_csv(caminho, parse_dates=["data"], **FORMATO)


if __name__ == "__main__":
    cru = pd.read_csv(CRU)
    print("--- Diagnóstico Inicial ---")
    print(cru.head())
    print(cru.shape)
    print(cru.dtypes)
    print("-" * 30)
    preparar()
    print(f"\n[Sucesso] O dado limpo foi salvo em '{LIMPO.relative_to(RAIZ)}'")

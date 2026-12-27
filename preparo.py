"""Camada 1: limpa o dado cru e salva o arquivo que o resto do app usa."""
import unicodedata
from pathlib import Path

import pandas as pd

RAIZ = Path(__file__).parent
CRU = RAIZ / "data" / "sales.csv"
LIMPO = RAIZ / "data" / "sales_limpo.csv"
FORMATO = {"sep": ";", "decimal": ",", "encoding": "utf-8"}


def padronizar_status(texto):
    """'  CONCLUÍDO ' e 'concluido' viram 'concluido'."""
    sem_acento = unicodedata.normalize("NFKD", str(texto)).encode("ascii", "ignore").decode()
    return sem_acento.strip().lower()


def limpar(cru):
    df = cru.copy()
    # Valor ilegível (ex.: "data-invalida") vira vazio, e a linha sai da base.
    df["data"] = pd.to_datetime(df["data"], format="%Y-%m-%d", errors="coerce")
    for coluna in ("quantidade", "preco_unitario"):
        df[coluna] = pd.to_numeric(df[coluna], errors="coerce")
    df = df.dropna(subset=["pedido_id", "data", "quantidade", "preco_unitario"])
    df["status"] = df["status"].map(padronizar_status)
    # Deduplica depois de padronizar, para variações de grafia não escaparem.
    df = df.drop_duplicates().drop_duplicates(subset="pedido_id")
    df["receita"] = (df["quantidade"] * df["preco_unitario"]).round(2)
    return df.sort_values(["data", "pedido_id"]).reset_index(drop=True)


def preparar(origem=CRU, destino=LIMPO):
    df = limpar(pd.read_csv(origem))
    df.to_csv(destino, index=False, date_format="%Y-%m-%d", **FORMATO)
    return df


def carregar(caminho=LIMPO):
    if not Path(caminho).exists():
        preparar(destino=caminho)
    return pd.read_csv(caminho, parse_dates=["data"], **FORMATO)


if __name__ == "__main__":
    lidas = len(pd.read_csv(CRU))
    salvos = len(preparar())
    print(f"{lidas} linhas lidas, {lidas - salvos} descartadas (repetidas ou inválidas), {salvos} salvas em {LIMPO}")

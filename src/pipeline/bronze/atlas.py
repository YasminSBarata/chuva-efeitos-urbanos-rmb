"""Bronze do Atlas Digital de Desastres: base completa (Brasil) em CSV, por URL direta.

Uso (na raiz do repositório):
    python -m src.pipeline.bronze.atlas
"""

import pandas as pd

from .. import manifest
from ..config import ATLAS_URL, BRONZE

DATASET = "atlas"
PASTA = BRONZE / "atlas"


def volume(caminho) -> tuple[int, int]:
    try:
        tabela = pd.read_csv(caminho, sep=";", dtype=str, encoding="utf-8")
    except UnicodeDecodeError:
        tabela = pd.read_csv(caminho, sep=";", dtype=str, encoding="latin-1")
    return tabela.shape


def main(force: bool = False) -> manifest.Relatorio:
    relatorio = manifest.Relatorio()
    manifest.coletar_arquivo(
        relatorio, DATASET, PASTA / ATLAS_URL.rsplit("/", 1)[-1], ATLAS_URL, "CSV",
        lambda destino: manifest.baixar(ATLAS_URL, destino), volume, force,
    )
    return relatorio


if __name__ == "__main__":
    from .__main__ import executar

    raise SystemExit(executar([DATASET]))

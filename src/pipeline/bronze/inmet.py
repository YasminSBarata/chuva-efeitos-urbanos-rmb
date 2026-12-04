"""Bronze do INMET: um ZIP anual de dados históricos, guardado inteiro.

Uso (na raiz do repositório):
    python -m src.pipeline.bronze.inmet
"""

import zipfile

import pandas as pd

from .. import manifest
from ..config import ANO_FIM, ANO_INICIO, BRONZE, ESTACOES_INMET, INMET_URL

DATASET = "inmet"
PASTA = BRONZE / "inmet"


def csvs_das_estacoes(zip_: zipfile.ZipFile) -> dict[str, str]:
    return {e: n for e in ESTACOES_INMET for n in zip_.namelist() if f"_{e}_" in n.upper()}


def volume(caminho) -> tuple[int, int]:
    """Linhas somadas e colunas das tabelas horárias das estações (sem as 8 linhas de metadados)."""
    linhas = colunas = 0
    with zipfile.ZipFile(caminho) as z:
        for nome in csvs_das_estacoes(z).values():
            with z.open(nome) as f:
                tabela = pd.read_csv(f, skiprows=8, sep=";", encoding="latin-1", dtype=str, index_col=False)
            # cada linha termina em ";", o que cria uma coluna vazia sem nome
            colunas = max(colunas, sum(not c.startswith("Unnamed") for c in tabela.columns))
            linhas += len(tabela)
    return linhas, colunas


def main(force: bool = False) -> manifest.Relatorio:
    relatorio = manifest.Relatorio()
    for ano in range(ANO_INICIO, ANO_FIM + 1):
        url = INMET_URL.format(ano=ano)
        destino = PASTA / f"{ano}.zip"
        antes = len(relatorio.erros)
        manifest.coletar_arquivo(
            relatorio, DATASET, destino, url, "ZIP", lambda d: manifest.baixar(url, d), volume, force
        )
        if len(relatorio.erros) == antes:
            with zipfile.ZipFile(destino) as z:
                for estacao in ESTACOES_INMET.keys() - csvs_das_estacoes(z).keys():
                    relatorio.avisos.append(f"{DATASET}: {ano} sem a estação {estacao}")
    return relatorio


if __name__ == "__main__":
    from .__main__ import executar

    raise SystemExit(executar([DATASET]))

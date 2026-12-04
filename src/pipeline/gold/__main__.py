"""Roda a gold inteira ou só as tabelas indicadas e grava o dicionário de dados.

Cada módulo de tabela expõe TABELA, HIPOTESES, ANALISE_SEGUINTE e DICIONARIO.
Além dos Parquets, a gold grava em data/gold/:
- dicionario_dados.csv: tabela, coluna, tipo, descrição, origem;
- mapa_hipoteses.csv: hipótese → tabela → análise que viria em seguida.

Uso (na raiz do repositório, depois da silver):
    python -m src.pipeline.gold [h1 h2 h3_estacao validacao ...]
"""

import argparse
import importlib
import sys
import time

import pandas as pd

from ..config import GOLD

# h3 e h3_resumo são da H3 inicial (substituída, nº 41); a H3 atual é h3_estacao
TABELAS = ("h1", "h2", "h2_resumo", "h3_estacao", "h3", "h3_resumo", "validacao")


def documentar(modulos) -> None:
    dicionario = pd.DataFrame(
        [(m.TABELA, col, tipo, desc, origem) for m in modulos for col, (tipo, desc, origem) in m.DICIONARIO.items()],
        columns=["tabela", "coluna", "tipo", "descricao", "origem"])
    mapa = pd.DataFrame([(h, m.TABELA, m.ANALISE_SEGUINTE) for m in modulos for h in m.HIPOTESES],
                        columns=["hipotese", "tabela", "analise_seguinte"])
    GOLD.mkdir(parents=True, exist_ok=True)
    dicionario.to_csv(GOLD / "dicionario_dados.csv", index=False)
    mapa.to_csv(GOLD / "mapa_hipoteses.csv", index=False)
    print(f"Dicionário: {len(dicionario)} colunas; mapa: {len(mapa)} hipóteses -> {GOLD}")


def executar(tabelas) -> int:
    erros, ok = [], []
    for nome in tabelas:
        inicio = time.time()
        modulo = importlib.import_module(f".{nome}", __package__)
        try:
            modulo.main()
        except Exception as erro:  # uma tabela com falha não impede as outras
            erros.append(f"{nome}: {erro}")
            continue
        ok.append(modulo)
        print(f"  ({nome}: {time.time() - inicio:.0f} s)\n")
    if ok:
        documentar(ok)
    print(f"Gold: {len(ok)} de {len(tabelas)} tabelas sem erro")
    for item in erros:
        print(f"  - {item}")
    return 1 if erros else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="python -m src.pipeline.gold", description="Tabelas analíticas (gold).")
    p.add_argument("tabelas", nargs="*", help=f"tabelas a gerar ({' '.join(TABELAS)}); sem argumento, todas")
    a = p.parse_args()
    if invalidas := set(a.tabelas) - set(TABELAS):
        p.error(f"tabela desconhecida: {', '.join(sorted(invalidas))}")
    sys.exit(executar(a.tabelas or TABELAS))

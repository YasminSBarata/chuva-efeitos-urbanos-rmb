"""Roda a silver inteira ou só as fontes indicadas.

Uso (na raiz do repositório, depois da bronze):
    python -m src.pipeline.silver [chirps inmet sinan sih atlas populacao]
"""

import argparse
import importlib
import sys
import time

FONTES = ("chirps", "inmet", "sinan", "sih", "atlas", "populacao")


def executar(fontes) -> int:
    erros = []
    for fonte in fontes:
        inicio = time.time()
        try:
            importlib.import_module(f".{fonte}", __package__).main()
        except Exception as erro:  # uma fonte com falha não impede as outras
            erros.append(f"{fonte}: {erro}")
            continue
        print(f"  ({fonte}: {time.time() - inicio:.0f} s)\n")
    print(f"Silver: {len(fontes) - len(erros)} de {len(fontes)} fontes sem erro")
    for item in erros:
        print(f"  - {item}")
    return 1 if erros else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="python -m src.pipeline.silver", description="Limpeza e padronização (silver).")
    p.add_argument("fontes", nargs="*", help=f"fontes a processar ({' '.join(FONTES)}); sem argumento, todas")
    a = p.parse_args()
    if invalidas := set(a.fontes) - set(FONTES):
        p.error(f"fonte desconhecida: {', '.join(sorted(invalidas))}")
    sys.exit(executar(a.fontes or FONTES))

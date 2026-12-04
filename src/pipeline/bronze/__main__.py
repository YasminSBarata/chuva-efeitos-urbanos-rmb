"""Roda a bronze inteira ou só as fontes indicadas.

Uso (na raiz do repositório):
    python -m src.pipeline.bronze [chirps malha inmet sinan sih atlas populacao] [--force]
"""

import argparse
import importlib
import sys

from .. import manifest

FONTES = ("chirps", "malha", "inmet", "sinan", "sih", "atlas", "populacao")


def executar(fontes, force=False) -> int:
    total = manifest.Relatorio()
    for fonte in fontes:
        try:
            r = importlib.import_module(f".{fonte}", __package__).main(force)
        except Exception as erro:  # uma fonte com falha não impede as outras
            total.erros.append(f"{fonte}: {erro}")
            continue
        total.baixados += r.baixados
        total.pulados += r.pulados
        total.avisos += r.avisos
        total.erros += r.erros
    print(f"\nBaixados: {total.baixados} | Pulados: {total.pulados}")
    for titulo, itens in (("Avisos", total.avisos), ("Erros", total.erros)):
        print(f"{titulo}: {len(itens)}")
        for item in itens:
            print(f"  - {item}")
    return 1 if total.erros else 0


if __name__ == "__main__":
    p = argparse.ArgumentParser(prog="python -m src.pipeline.bronze", description="Coleta da camada bronze.")
    p.add_argument("fontes", nargs="*", help=f"fontes a coletar ({' '.join(FONTES)}); sem argumento, todas")
    p.add_argument("--force", action="store_true", help="baixa de novo mesmo o que já está no manifesto")
    a = p.parse_args()
    if invalidas := set(a.fontes) - set(FONTES):
        p.error(f"fonte desconhecida: {', '.join(sorted(invalidas))}")
    sys.exit(executar(a.fontes or FONTES, a.force))

"""Bronze do SINAN Leptospirose: um .dbc nacional por ano, do FTP do DATASUS.

Uso (na raiz do repositório):
    python -m src.pipeline.bronze.sinan
"""

from .. import manifest
from ..config import ANO_FIM, ANO_INICIO, BRONZE, DATASUS_FTP, SINAN_PASTA_FINAL, SINAN_PASTA_PRELIM

DATASET = "sinan"
PASTA = BRONZE / "sinan"


def main(force: bool = False) -> manifest.Relatorio:
    relatorio = manifest.Relatorio()
    pastas = [(p, manifest.listar_ftp(p)) for p in (SINAN_PASTA_FINAL, SINAN_PASTA_PRELIM)]
    for ano in range(ANO_INICIO, ANO_FIM + 1):
        nome = f"LEPTBR{ano % 100:02d}.DBC"
        achado = next(((p, nomes[nome]) for p, nomes in pastas if nome in nomes), None)
        if achado is None:
            relatorio.erros.append(f"{DATASET}: {nome} não existe em FINAIS nem em PRELIM")
            continue
        pasta, original = achado
        if pasta == SINAN_PASTA_PRELIM:
            relatorio.avisos.append(f"{DATASET}: {ano} é dado preliminar")
        manifest.coletar_arquivo(
            relatorio, DATASET, PASTA / original, f"ftp://{DATASUS_FTP}{pasta}/{original}", "DBC",
            lambda destino: manifest.baixar_ftp(pasta, original, destino), manifest.volume_dbc, force,
        )
    return relatorio


if __name__ == "__main__":
    from .__main__ import executar

    raise SystemExit(executar([DATASET]))

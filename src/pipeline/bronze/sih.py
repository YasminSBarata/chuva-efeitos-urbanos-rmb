"""Bronze do SIH: AIH Reduzida do Pará, um .dbc por mês de processamento.

Uso (na raiz do repositório):
    python -m src.pipeline.bronze.sih
"""

from .. import manifest
from ..config import ANO_FIM, ANO_INICIO, BRONZE, DATASUS_FTP, SIH_MESES_MARGEM, SIH_PASTA

DATASET = "sih"
PASTA = BRONZE / "sih"


def meses():
    """(ano, mes, na_margem) do período e da margem depois de ANO_FIM."""
    no_periodo = (ANO_FIM - ANO_INICIO + 1) * 12
    for i in range(no_periodo + SIH_MESES_MARGEM):
        yield ANO_INICIO + i // 12, i % 12 + 1, i >= no_periodo


def main(force: bool = False) -> manifest.Relatorio:
    relatorio = manifest.Relatorio()
    publicados = manifest.listar_ftp(SIH_PASTA)
    for ano, mes, na_margem in meses():
        nome = f"RDPA{ano % 100:02d}{mes:02d}.DBC"
        if nome not in publicados:
            lista = relatorio.avisos if na_margem else relatorio.erros
            lista.append(f"{DATASET}: {nome} ({'margem incompleta' if na_margem else 'mês do período'}) não publicado")
            continue
        original = publicados[nome]
        manifest.coletar_arquivo(
            relatorio, DATASET, PASTA / original, f"ftp://{DATASUS_FTP}{SIH_PASTA}/{original}", "DBC",
            lambda destino: manifest.baixar_ftp(SIH_PASTA, original, destino), manifest.volume_dbc, force,
        )
    return relatorio


if __name__ == "__main__":
    from .__main__ import executar

    raise SystemExit(executar([DATASET]))

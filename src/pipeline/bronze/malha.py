"""Bronze da malha municipal: polígonos dos municípios (geobr/IPEA).

Baixa o arquivo Parquet que o pacote geobr usaria, sem alterá-lo, para que a
estatística zonal do CHIRPS na silver não dependa de cache local do geobr.

Uso (na raiz do repositório):
    .venv/bin/python -m src.pipeline.bronze.malha
"""

import pyarrow.parquet as pq

from .. import manifest
from ..config import BRONZE, MALHA_URL

DATASET = "malha_municipal_geobr"
PASTA = BRONZE / "malha_municipal"


def caminho():
    return PASTA / MALHA_URL.rsplit("/", 1)[-1]


def main(force: bool = False) -> manifest.Relatorio:
    destino = caminho()
    if not force and manifest.ja_coletado(destino, manifest.ler()):
        print(f"Malha: {destino.name} já na bronze.")
        return manifest.Relatorio(pulados=1)
    data_coleta = manifest.agora()
    print(f"Malha: baixando {MALHA_URL}")
    manifest.baixar(MALHA_URL, destino)
    meta = pq.read_metadata(destino)
    manifest.gravar([
        manifest.Registro(
            dataset=DATASET,
            arquivo=manifest.caminho_relativo(destino),
            url=MALHA_URL,
            data_coleta=data_coleta,
            formato="GeoParquet",
            sha256=manifest.sha256(destino),
            linhas=meta.num_rows,
            colunas=meta.num_columns,
        )
    ])
    print("Malha: bronze completa.")
    return manifest.Relatorio(baixados=1)


if __name__ == "__main__":
    main()

"""Bronze do CHIRPS v3: baixa um GeoTIFF mensal por mês do recorte temporal.

Uso (na raiz do repositório):
    .venv/bin/python -m src.pipeline.bronze.chirps

Reexecutável: arquivos já baixados cujo hash bate com o manifesto são pulados.
"""

from concurrent.futures import ThreadPoolExecutor, as_completed

import rasterio

from .. import manifest
from ..config import ANO_FIM, ANO_INICIO, BRONZE, CHIRPS_NOME_ARQUIVO, CHIRPS_URL_BASE

DATASET = "chirps_v3"
PASTA = BRONZE / "chirps"


def meses():
    for ano in range(ANO_INICIO, ANO_FIM + 1):
        for mes in range(1, 13):
            yield ano, mes


def coletar(ano: int, mes: int) -> manifest.Registro:
    nome = CHIRPS_NOME_ARQUIVO.format(ano=ano, mes=mes)
    url = f"{CHIRPS_URL_BASE}/{nome}"
    destino = PASTA / nome
    data_coleta = manifest.agora()
    manifest.baixar(url, destino)
    with rasterio.open(destino) as r:
        linhas, colunas = r.height, r.width
    return manifest.Registro(
        dataset=DATASET,
        arquivo=manifest.caminho_relativo(destino),
        url=url,
        data_coleta=data_coleta,
        formato="GeoTIFF",
        sha256=manifest.sha256(destino),
        linhas=linhas,
        colunas=colunas,
    )


def main(force: bool = False) -> manifest.Relatorio:
    atual = manifest.ler()
    pendentes = [
        (a, m) for a, m in meses()
        if force or not manifest.ja_coletado(PASTA / CHIRPS_NOME_ARQUIVO.format(ano=a, mes=m), atual)
    ]
    total = len(list(meses()))
    print(f"CHIRPS: {total - len(pendentes)} de {total} meses já na bronze; baixando {len(pendentes)}.")

    registros = []
    # 4 downloads simultâneos: rápido sem sobrecarregar o servidor do CHC.
    with ThreadPoolExecutor(max_workers=4) as pool:
        futuros = {pool.submit(coletar, a, m): (a, m) for a, m in pendentes}
        for i, futuro in enumerate(as_completed(futuros), 1):
            registros.append(futuro.result())
            if i % 24 == 0 or i == len(pendentes):
                print(f"  {i}/{len(pendentes)}")
                manifest.gravar(registros)  # grava aos poucos: uma falha não perde o que já baixou
                registros = []
    manifest.gravar(registros)
    print("CHIRPS: bronze completa.")
    return manifest.Relatorio(baixados=len(pendentes), pulados=total - len(pendentes))


if __name__ == "__main__":
    main()

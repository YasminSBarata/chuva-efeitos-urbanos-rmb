"""Bronze do INMET: só os CSVs das estações da RMB, tirados do ZIP anual sem baixá-lo inteiro.

O INMET publica um ZIP por ano com todas as estações do Brasil (~110 MB). O servidor
aceita pedidos parciais (HTTP Range), então o coletor lê só o índice do ZIP e os
arquivos de A201 e A202. Cada CSV é gravado exatamente como está dentro do ZIP
(o zipfile confere o CRC-32 na extração). Registro de decisões, nº 9 e 12.

Uso (na raiz do repositório):
    python -m src.pipeline.bronze.inmet
"""

import io
import time
import zipfile
from pathlib import PurePosixPath

import pandas as pd
import requests

from .. import manifest
from ..config import ANO_FIM, ANO_INICIO, BRONZE, ESTACOES_INMET, INMET_URL

DATASET = "inmet"
PASTA = BRONZE / "inmet"


class ArquivoRemoto(io.RawIOBase):
    """Arquivo somente leitura sobre HTTP, lido por partes com o cabeçalho Range."""

    def __init__(self, url: str, sessao: requests.Session):
        self.url, self.sessao, self.pos = url, sessao, 0
        r = sessao.get(url, headers={"Range": "bytes=0-0"}, timeout=60)
        r.raise_for_status()
        if r.status_code != 206:
            raise IOError(f"{url}: o servidor não aceitou leitura parcial (HTTP {r.status_code})")
        self.tamanho = int(r.headers["Content-Range"].rsplit("/", 1)[1])

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, deslocamento, origem=io.SEEK_SET):
        base = {io.SEEK_SET: 0, io.SEEK_CUR: self.pos, io.SEEK_END: self.tamanho}[origem]
        self.pos = base + deslocamento
        return self.pos

    def readinto(self, buffer):
        if self.pos >= self.tamanho or len(buffer) == 0:
            return 0
        fim = min(self.pos + len(buffer), self.tamanho) - 1
        r = self.sessao.get(self.url, headers={"Range": f"bytes={self.pos}-{fim}"}, timeout=120)
        r.raise_for_status()
        if r.status_code != 206 or len(r.content) != fim - self.pos + 1:
            raise IOError(f"{self.url}: resposta parcial inesperada (HTTP {r.status_code})")
        buffer[: len(r.content)] = r.content
        self.pos += len(r.content)
        return len(r.content)


def estacao_do_arquivo(nome: str) -> str | None:
    return next((e for e in ESTACOES_INMET if f"_{e}_" in nome.upper()), None)


def volume(caminho) -> tuple[int, int]:
    """Linhas e colunas da tabela horária (sem as 8 linhas de metadados)."""
    tabela = pd.read_csv(caminho, skiprows=8, sep=";", encoding="latin-1", dtype=str, index_col=False)
    # cada linha termina em ";", o que cria uma coluna vazia sem nome
    return len(tabela), sum(not c.startswith("Unnamed") for c in tabela.columns)


def ja_coletados(ano: int) -> bool:
    """True se as estações do ano já estão no manifesto e íntegras no disco."""
    tabela = manifest.ler()
    linhas = tabela[(tabela["dataset"] == DATASET) & tabela["arquivo"].str.startswith(
        manifest.caminho_relativo(PASTA / str(ano)) + "/")]
    estacoes = {estacao_do_arquivo(a) for a in linhas["arquivo"]}
    if estacoes != set(ESTACOES_INMET):
        return False
    return all(manifest.ja_coletado(manifest.RAIZ / a, tabela) for a in linhas["arquivo"])


def extrair(zip_: zipfile.ZipFile, membro: str, destino) -> None:
    """Grava um arquivo do ZIP remoto em .part e só renomeia se a extração (com CRC) completar."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_name(destino.name + ".part")
    try:
        with zip_.open(membro) as origem, open(temporario, "wb") as f:
            while bloco := origem.read(1 << 20):
                f.write(bloco)
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)


def coletar_ano(relatorio: manifest.Relatorio, ano: int, force: bool, tentativas: int = 3) -> None:
    url = INMET_URL.format(ano=ano)
    for tentativa in range(1, tentativas + 1):
        try:
            with requests.Session() as sessao:
                remoto = io.BufferedReader(ArquivoRemoto(url, sessao), buffer_size=1 << 20)
                with zipfile.ZipFile(remoto) as z:
                    membros = {estacao_do_arquivo(n): n for n in z.namelist() if estacao_do_arquivo(n)}
                    for estacao in ESTACOES_INMET.keys() - membros.keys():
                        relatorio.avisos.append(f"{DATASET}: {ano} sem a estação {estacao}")
                    for estacao, membro in sorted(membros.items()):
                        destino = PASTA / str(ano) / PurePosixPath(membro).name
                        manifest.coletar_arquivo(
                            relatorio, DATASET, destino, f"{url}#{membro}", "CSV",
                            lambda d, m=membro: extrair(z, m, d), volume, force,
                        )
            return
        except (requests.RequestException, IOError, zipfile.BadZipFile) as erro:
            if tentativa == tentativas:
                relatorio.erros.append(f"{DATASET}: {ano}: {erro}")
                return
            time.sleep(5 * tentativa)


def main(force: bool = False) -> manifest.Relatorio:
    relatorio = manifest.Relatorio()
    for ano in range(ANO_INICIO, ANO_FIM + 1):
        try:
            if not force and ja_coletados(ano):
                relatorio.pulados += len(ESTACOES_INMET)
                continue
        except manifest.HashDivergente as erro:
            relatorio.erros.append(f"{DATASET}: {erro}")
            continue
        coletar_ano(relatorio, ano, force)
    return relatorio


if __name__ == "__main__":
    from .__main__ import executar

    raise SystemExit(executar([DATASET]))

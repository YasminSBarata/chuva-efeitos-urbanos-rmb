"""Bronze do INMET: só os CSVs das estações de interesse, lidos de dentro do ZIP anual.

O servidor aceita pedidos parciais (HTTP Range), então não é preciso baixar o ZIP
de ~90 MB com todas as estações do país. Cada CSV é gravado byte a byte como está no ZIP.

Uso (na raiz do repositório):
    python -m src.pipeline.bronze.inmet
"""

import io
import time
import zipfile

import pandas as pd
import requests

from .. import manifest
from ..config import ANO_FIM, ANO_INICIO, BRONZE, ESTACOES_INMET, INMET_URL

DATASET = "inmet"
PASTA = BRONZE / "inmet"


class ArquivoRemoto(io.RawIOBase):
    """Arquivo HTTP com acesso aleatório, para o zipfile ler só o que precisa."""

    def __init__(self, url: str):
        self.url, self.pos, self.sessao = url, 0, requests.Session()
        self.tamanho = int(self._pedir(0, 0).headers["content-range"].rsplit("/", 1)[1])

    def _pedir(self, inicio: int, fim: int, tentativas: int = 3):
        for tentativa in range(1, tentativas + 1):
            try:
                r = self.sessao.get(self.url, headers={"Range": f"bytes={inicio}-{fim}"}, timeout=120, stream=True)
                r.raise_for_status()
                if r.status_code != 206:  # sem isto, um 200 traria o ZIP inteiro como se fosse o trecho
                    r.close()
                    raise RuntimeError(f"servidor não aceitou o pedido parcial (HTTP {r.status_code})")
                if len(r.content) != fim - inicio + 1:
                    raise IOError("resposta parcial incompleta")
                return r
            except (requests.RequestException, IOError):
                if tentativa == tentativas:
                    raise
                time.sleep(5 * tentativa)

    def readable(self):
        return True

    def seekable(self):
        return True

    def tell(self):
        return self.pos

    def seek(self, deslocamento, origem=0):
        self.pos = (0, self.pos, self.tamanho)[origem] + deslocamento
        return self.pos

    def readinto(self, buffer):
        n = min(len(buffer), self.tamanho - self.pos)
        if n <= 0:
            return 0
        buffer[:n] = self._pedir(self.pos, self.pos + n - 1).content
        self.pos += n
        return n


def abrir_zip(url: str) -> zipfile.ZipFile:
    return zipfile.ZipFile(io.BufferedReader(ArquivoRemoto(url), 1 << 18))


def csvs_das_estacoes(zip_: zipfile.ZipFile) -> dict[str, str]:
    return {e: n for e in ESTACOES_INMET for n in zip_.namelist() if f"_{e}_" in n.upper()}


def extrair(zip_: zipfile.ZipFile, membro: str, destino) -> None:
    """Grava o membro do ZIP em .part e só renomeia se ler tudo (o zipfile confere o CRC)."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_name(destino.name + ".part")
    try:
        temporario.write_bytes(zip_.read(membro))
        temporario.replace(destino)
    finally:
        temporario.unlink(missing_ok=True)


def volume(caminho) -> tuple[int, int]:
    """(linhas, colunas) da tabela horária, sem as 8 linhas de metadados."""
    tabela = pd.read_csv(caminho, skiprows=8, sep=";", encoding="latin-1", dtype=str, index_col=False)
    # cada linha termina em ";", o que cria uma coluna vazia sem nome
    return len(tabela), sum(not c.startswith("Unnamed") for c in tabela.columns)


def main(force: bool = False) -> manifest.Relatorio:
    relatorio = manifest.Relatorio()
    for ano in range(ANO_INICIO, ANO_FIM + 1):
        url = INMET_URL.format(ano=ano)
        try:
            with abrir_zip(url) as z:
                membros = csvs_das_estacoes(z)
                for estacao in ESTACOES_INMET.keys() - membros.keys():
                    relatorio.avisos.append(f"{DATASET}: {ano} sem a estação {estacao}")
                for membro in membros.values():
                    manifest.coletar_arquivo(
                        relatorio, DATASET, PASTA / membro.rsplit("/", 1)[-1], f"{url}#{membro}", "CSV",
                        lambda destino: extrair(z, membro, destino), volume, force,
                    )
        except Exception as erro:
            relatorio.erros.append(f"{DATASET}: {ano}: {erro}")
    return relatorio


if __name__ == "__main__":
    from .__main__ import executar

    raise SystemExit(executar([DATASET]))

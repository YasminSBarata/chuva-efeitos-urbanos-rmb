"""Manifesto da camada bronze e download de arquivos brutos.

Cada arquivo baixado para a bronze ganha uma linha em data/bronze/manifest.csv com
fonte, data de coleta, formato e hash. O arquivo baixado nunca é alterado.
"""

import hashlib
import time
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from .config import BRONZE, RAIZ

MANIFESTO = BRONZE / "manifest.csv"
COLUNAS = ["dataset", "arquivo", "url", "data_coleta", "formato", "sha256", "linhas", "colunas"]
FUSO = ZoneInfo("America/Belem")


@dataclass
class Registro:
    dataset: str
    arquivo: str  # caminho relativo à raiz do repositório
    url: str
    data_coleta: str  # data e hora local de Belém, ISO 8601
    formato: str
    sha256: str
    linhas: int
    colunas: int


def sha256(caminho: Path) -> str:
    h = hashlib.sha256()
    with open(caminho, "rb") as f:
        for bloco in iter(lambda: f.read(1 << 20), b""):
            h.update(bloco)
    return h.hexdigest()


def agora() -> str:
    return datetime.now(FUSO).isoformat(timespec="seconds")


def caminho_relativo(caminho: Path) -> str:
    return caminho.resolve().relative_to(RAIZ).as_posix()


def ler() -> pd.DataFrame:
    if MANIFESTO.exists() and MANIFESTO.stat().st_size > 0:
        return pd.read_csv(MANIFESTO, dtype=str)
    return pd.DataFrame(columns=COLUNAS)


def ja_coletado(caminho: Path, manifesto: pd.DataFrame) -> bool:
    """True se o arquivo existe e o hash bate com o registrado no manifesto."""
    if not caminho.exists():
        return False
    linha = manifesto[manifesto["arquivo"] == caminho_relativo(caminho)]
    return len(linha) == 1 and linha["sha256"].iloc[0] == sha256(caminho)


def gravar(registros: list[Registro]) -> None:
    """Insere ou substitui as linhas dos arquivos informados no manifesto."""
    if not registros:
        return
    novos = pd.DataFrame([asdict(r) for r in registros], columns=COLUNAS).astype(str)
    atual = ler()
    atual = atual[~atual["arquivo"].isin(novos["arquivo"])]
    tabela = pd.concat([atual, novos], ignore_index=True).sort_values(["dataset", "arquivo"])
    MANIFESTO.parent.mkdir(parents=True, exist_ok=True)
    tabela.to_csv(MANIFESTO, index=False)


def baixar(url: str, destino: Path, tentativas: int = 3) -> None:
    """Baixa url para destino; grava em .part e só renomeia se completar."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_name(destino.name + ".part")
    for tentativa in range(1, tentativas + 1):
        try:
            with requests.get(url, stream=True, timeout=120) as r:
                r.raise_for_status()
                esperado = int(r.headers.get("content-length", 0))
                with open(temporario, "wb") as f:
                    for bloco in r.iter_content(1 << 20):
                        f.write(bloco)
            if esperado and temporario.stat().st_size != esperado:
                raise IOError(f"download incompleto: {temporario.stat().st_size} de {esperado} bytes")
            temporario.replace(destino)
            return
        except (requests.RequestException, IOError) as erro:
            temporario.unlink(missing_ok=True)
            if tentativa == tentativas:
                raise RuntimeError(f"falha ao baixar {url}: {erro}") from erro
            time.sleep(5 * tentativa)

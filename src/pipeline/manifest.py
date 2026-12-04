"""Manifesto da camada bronze e download de arquivos brutos.

Cada arquivo baixado para a bronze ganha uma linha em data/bronze/manifest.csv com
fonte, data de coleta, formato e hash. O arquivo baixado nunca é alterado.
"""

import ftplib
import hashlib
import struct
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

import pandas as pd
import requests

from .config import BRONZE, DATASUS_FTP, RAIZ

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


@dataclass
class Relatorio:
    baixados: int = 0
    pulados: int = 0
    avisos: list[str] = field(default_factory=list)
    erros: list[str] = field(default_factory=list)


class HashDivergente(RuntimeError):
    pass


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
    """True se o arquivo existe e o hash bate com o manifesto.

    Hash diferente do registrado é erro: o arquivo não é sobrescrito (use --force).
    """
    if not caminho.exists():
        return False
    linha = manifesto[manifesto["arquivo"] == caminho_relativo(caminho)]
    if linha.empty:
        return False
    if linha["sha256"].iloc[0] != sha256(caminho):
        raise HashDivergente(
            f"{caminho_relativo(caminho)}: sha256 no disco difere do manifesto (use --force para baixar de novo)"
        )
    return True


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
        except BaseException:
            temporario.unlink(missing_ok=True)
            raise


def baixar_ftp(pasta: str, nome: str, destino: Path, tentativas: int = 3) -> None:
    """Baixa um arquivo do FTP do DATASUS; grava em .part e só renomeia se completar."""
    destino.parent.mkdir(parents=True, exist_ok=True)
    temporario = destino.with_name(destino.name + ".part")
    for tentativa in range(1, tentativas + 1):
        try:
            with ftplib.FTP(DATASUS_FTP, timeout=120) as ftp:
                ftp.login()
                ftp.voidcmd("TYPE I")
                esperado = ftp.size(f"{pasta}/{nome}")
                with open(temporario, "wb") as f:
                    ftp.retrbinary(f"RETR {pasta}/{nome}", f.write)
            if esperado and temporario.stat().st_size != esperado:
                raise IOError(f"download incompleto: {temporario.stat().st_size} de {esperado} bytes")
            temporario.replace(destino)
            return
        except ftplib.all_errors as erro:
            temporario.unlink(missing_ok=True)
            if tentativa == tentativas:
                raise RuntimeError(f"falha ao baixar ftp://{DATASUS_FTP}{pasta}/{nome}: {erro}") from erro
            time.sleep(5 * tentativa)
        except BaseException:
            temporario.unlink(missing_ok=True)
            raise


def listar_ftp(pasta: str) -> dict[str, str]:
    """Arquivos de uma pasta do FTP do DATASUS: nome em maiúsculas -> nome original."""
    with ftplib.FTP(DATASUS_FTP, timeout=120) as ftp:
        ftp.login()
        ftp.cwd(pasta)
        return {n.upper(): n for n in ftp.nlst()}


def volume_dbc(caminho: Path) -> tuple[int, int]:
    """(linhas, colunas) de um .dbc: o cabeçalho DBF no início do arquivo não é comprimido."""
    with open(caminho, "rb") as f:
        inicio = f.read(32)
        linhas, tamanho = struct.unpack("<IH", inicio[4:10])
        campos = f.read(tamanho - 32)
    colunas = 0
    while colunas * 32 < len(campos) and campos[colunas * 32] != 0x0D:
        colunas += 1
    return linhas, colunas


def coletar_arquivo(relatorio, dataset, destino, url, formato, baixar_em, volume, force=False) -> None:
    """Coleta um arquivo (pula se íntegro) e registra no manifesto; falha vira erro no relatório."""
    try:
        if not force and ja_coletado(destino, ler()):
            relatorio.pulados += 1
            return
        data_coleta = agora()
        baixar_em(destino)
        linhas, colunas = volume(destino)
        gravar([Registro(dataset, caminho_relativo(destino), url, data_coleta, formato,
                         sha256(destino), linhas, colunas)])
        relatorio.baixados += 1
        print(f"  {dataset}: {destino.name}", flush=True)
    except Exception as erro:
        relatorio.erros.append(f"{dataset}: {destino.name}: {erro}")


"""Leitura dos .dbc do DATASUS (SINAN, SIH) só com as colunas usadas.

O .dbc é um DBF comprimido. `pyreaddbc.dbc2dbf` descomprime para um .dbf temporário;
como cada registro do DBF tem largura fixa, as colunas pedidas são recortadas direto
dos bytes (numpy), sem interpretar as outras 80 a 120 colunas. Tudo volta como texto
sem espaços nas pontas; a conversão de tipo fica com quem chama.
"""

import struct
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from pyreaddbc import dbc2dbf


def campos_dbf(dados: bytes) -> tuple[int, int, int, dict[str, tuple[int, int]]]:
    """(linhas, tamanho do cabeçalho, tamanho do registro, {campo: (início, largura)})."""
    linhas, cabecalho, registro = struct.unpack("<IHH", dados[4:12])
    campos, inicio, pos = {}, 1, 32  # o byte 0 de cada registro marca exclusão
    while dados[pos] != 0x0D:
        nome = dados[pos:pos + 11].split(b"\x00")[0].decode("latin-1")
        largura = dados[pos + 16]
        campos[nome] = (inicio, largura)
        inicio += largura
        pos += 32
    return linhas, cabecalho, registro, campos


def ler_dbc(caminho: Path, colunas: list[str]) -> pd.DataFrame:
    with tempfile.TemporaryDirectory() as tmp:
        dbf = Path(tmp) / "arquivo.dbf"
        dbc2dbf(str(caminho), str(dbf))
        dados = dbf.read_bytes()
    linhas, cabecalho, registro, campos = campos_dbf(dados)
    faltando = [c for c in colunas if c not in campos]
    if faltando:
        raise KeyError(f"{caminho.name}: colunas ausentes {faltando}")
    corpo = np.frombuffer(dados, dtype=np.uint8, count=linhas * registro, offset=cabecalho).reshape(linhas, registro)
    ativos = corpo[:, 0] != ord("*")
    saida = {}
    for c in colunas:
        inicio, largura = campos[c]
        bloco = np.ascontiguousarray(corpo[ativos, inicio:inicio + largura]).view(f"S{largura}").ravel()
        saida[c] = pd.Series(np.char.strip(np.char.decode(bloco, "latin-1")), dtype="string")
    return pd.DataFrame(saida)

"""Silver do CHIRPS v3: chuva mensal por município da RMB.

Para cada GeoTIFF mensal da bronze, calcula a chuva média de cada município,
ponderando cada pixel pela fração dele que cai dentro do polígono (exactextract).
Pixels com -9999 (sem estimativa, sobre a água) ficam fora da média.

Saída: data/silver/chirps_mensal.parquet, uma linha por município × mês.

Uso (na raiz do repositório, depois da bronze):
    .venv/bin/python -m src.pipeline.silver.chirps
"""

import math

import geopandas as gpd
import numpy as np
import pandas as pd
import rasterio
from exactextract import exact_extract
from exactextract.raster import NumPyRasterSource

from ..bronze import chirps as bronze_chirps
from ..bronze import malha as bronze_malha
from ..config import ANO_FIM, ANO_INICIO, CHIRPS_NODATA, CHIRPS_NOME_ARQUIVO, MUNICIPIOS_RMB, SILVER
from .qualidade import marcar_atipicos

SAIDA = SILVER / "chirps_mensal.parquet"
MARGEM_GRAUS = 0.1  # folga em torno da RMB ao recortar o raster na memória


def carregar_municipios() -> gpd.GeoDataFrame:
    malha = gpd.read_parquet(bronze_malha.caminho())
    malha["cod_ibge"] = malha["code_muni"].astype("int64")
    rmb = malha[malha["cod_ibge"].isin(MUNICIPIOS_RMB)].copy()
    if len(rmb) != len(MUNICIPIOS_RMB):
        faltando = set(MUNICIPIOS_RMB) - set(rmb["cod_ibge"])
        raise ValueError(f"municípios ausentes na malha: {faltando}")
    # A malha vem em SIRGAS 2000 e o CHIRPS em WGS 84. A diferença é de
    # centímetros, mas reprojetamos para que a sobreposição seja exata.
    rmb = rmb.to_crs("EPSG:4326")
    return rmb[["cod_ibge", "geometry"]].reset_index(drop=True)


def janela(transform, bounds):
    """Linhas e colunas inteiras do raster que cobrem bounds (com margem)."""
    xmin, ymin, xmax, ymax = bounds
    res_x, res_y = transform.a, -transform.e
    col0 = math.floor((xmin - MARGEM_GRAUS - transform.c) / res_x)
    col1 = math.ceil((xmax + MARGEM_GRAUS - transform.c) / res_x)
    lin0 = math.floor((transform.f - (ymax + MARGEM_GRAUS)) / res_y)
    lin1 = math.ceil((transform.f - (ymin - MARGEM_GRAUS)) / res_y)
    return lin0, lin1, col0, col1


def extrair_mes(caminho, municipios: gpd.GeoDataFrame) -> pd.DataFrame:
    with rasterio.open(caminho) as r:
        if r.crs.to_epsg() != 4326:
            raise ValueError(f"{caminho.name}: CRS inesperado {r.crs}")
        lin0, lin1, col0, col1 = janela(r.transform, municipios.total_bounds)
        dados = r.read(1, window=((lin0, lin1), (col0, col1))).astype("float64")
        t = r.transform
    xmin, xmax = t.c + col0 * t.a, t.c + col1 * t.a
    ymax, ymin = t.f + lin0 * t.e, t.f + lin1 * t.e

    valores_invalidos = np.unique(dados[(dados < 0) & (dados != CHIRPS_NODATA)])
    if valores_invalidos.size:
        raise ValueError(f"{caminho.name}: valores negativos inesperados {valores_invalidos[:5]}")

    chuva = NumPyRasterSource(dados, xmin, ymin, xmax, ymax, nodata=CHIRPS_NODATA, srs_wkt=municipios.crs.to_wkt())
    agua = NumPyRasterSource(
        (dados == CHIRPS_NODATA).astype("float64"), xmin, ymin, xmax, ymax, srs_wkt=municipios.crs.to_wkt()
    )
    # mean e count ignoram -9999; count = soma das frações dos pixels válidos.
    r1 = exact_extract(chuva, municipios, ["mean", "count"], include_cols=["cod_ibge"], output="pandas")
    # sum da máscara de água = quantos pixels (em frações) do município não têm estimativa.
    r2 = exact_extract(agua, municipios, ["sum"], include_cols=["cod_ibge"], output="pandas")
    return r1.merge(r2, on="cod_ibge").rename(
        columns={"mean": "chuva_mm", "count": "pixels_validos", "sum": "pixels_sem_estimativa"}
    )


def validar(df: pd.DataFrame) -> None:
    """Validações de qualidade (registro de decisões, nº 5). Para o pipeline se falhar."""
    n_meses = (ANO_FIM - ANO_INICIO + 1) * 12
    erros = []
    if len(df) != len(MUNICIPIOS_RMB) * n_meses:
        erros.append(f"esperadas {len(MUNICIPIOS_RMB) * n_meses} linhas, há {len(df)}")
    if set(df["cod_ibge"]) != set(MUNICIPIOS_RMB):
        erros.append("conjunto de municípios diferente do recorte")
    if df.duplicated(["cod_ibge", "ano_mes"]).any():
        erros.append("chave cod_ibge + ano_mes duplicada")
    contagem = df.groupby("cod_ibge")["ano_mes"].nunique()
    if (contagem != n_meses).any():
        erros.append(f"municípios sem os {n_meses} meses: {contagem[contagem != n_meses].to_dict()}")
    if df["chuva_mm"].isna().any():
        erros.append(f"{df['chuva_mm'].isna().sum()} valores de chuva ausentes")
    if (df["chuva_mm"] < 0).any():
        erros.append("chuva negativa")
    if (df["pixels_validos"] <= 0).any():
        erros.append("município sem nenhum pixel válido em algum mês")
    if erros:
        raise ValueError("validação da silver do CHIRPS falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    municipios = carregar_municipios()
    partes = []
    for ano, mes in bronze_chirps.meses():
        caminho = bronze_chirps.PASTA / CHIRPS_NOME_ARQUIVO.format(ano=ano, mes=mes)
        if not caminho.exists():
            raise FileNotFoundError(f"{caminho} não existe: rode antes a bronze do CHIRPS")
        parte = extrair_mes(caminho, municipios)
        parte["ano"], parte["mes"] = ano, mes
        partes.append(parte)

    df = pd.concat(partes, ignore_index=True)
    df["municipio"] = df["cod_ibge"].map(MUNICIPIOS_RMB)
    df["ano_mes"] = df["ano"].astype(str) + "-" + df["mes"].astype(str).str.zfill(2)
    df = df.astype({
        "cod_ibge": "int32", "ano": "int16", "mes": "int8",
        "chuva_mm": "float64", "pixels_validos": "float64", "pixels_sem_estimativa": "float64",
        "municipio": "string", "ano_mes": "string",
    })
    df["chuva_atipica"] = marcar_atipicos(df["chuva_mm"], [df["cod_ibge"], df["mes"]])  # nº 22
    df = df[["cod_ibge", "municipio", "ano_mes", "ano", "mes", "chuva_mm", "pixels_validos", "pixels_sem_estimativa",
             "chuva_atipica"]]
    df = df.sort_values(["cod_ibge", "ano_mes"]).reset_index(drop=True)

    validar(df)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"CHIRPS silver: {len(df)} linhas × {df.shape[1]} colunas -> {SAIDA}")
    print(f"  meses com chuva atípica (mesmo mês do calendário): {int(df['chuva_atipica'].sum())}")


if __name__ == "__main__":
    main()

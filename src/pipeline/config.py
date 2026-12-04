"""Configuração central do pipeline: recorte, municípios e caminhos.

Tudo que define o recorte da pesquisa fica aqui, para que bronze, silver e gold
usem exatamente os mesmos valores.
"""

from pathlib import Path

# --- Caminhos -----------------------------------------------------------------
RAIZ = Path(__file__).resolve().parents[2]
DATA = RAIZ / "data"
BRONZE = DATA / "bronze"
SILVER = DATA / "silver"
GOLD = DATA / "gold"

# --- Recorte temporal ---------------------------------------------------------
ANO_INICIO = 2008
ANO_FIM = 2024

# --- Recorte espacial: 7 municípios da RMB ------------------------------------
# Código IBGE de 7 dígitos. Os sistemas do DATASUS (SINAN, SIH) usam 6 dígitos,
# isto é, o código IBGE sem o dígito verificador final.
# Conferidos em 2026-12-03 na API de localidades do IBGE:
# https://servicodados.ibge.gov.br/api/v1/localidades/estados/15/municipios
MUNICIPIOS_RMB = {
    1501402: "Belém",
    1500800: "Ananindeua",
    1504422: "Marituba",
    1501501: "Benevides",
    1506351: "Santa Bárbara do Pará",
    1506500: "Santa Izabel do Pará",
    1502400: "Castanhal",
}


def cod_ibge6(cod_ibge7: int) -> int:
    """Converte o código IBGE de 7 dígitos no de 6 usado pelo DATASUS."""
    return cod_ibge7 // 10


MUNICIPIOS_RMB_6 = {cod_ibge6(c): c for c in MUNICIPIOS_RMB}

# --- CHIRPS v3 (chuva mensal estimada) ----------------------------------------
# Recorte "latam" do produto mensal final. Na RMB é idêntico ao arquivo global
# (registro de decisões, nº 1). Um GeoTIFF por mês, em mm/mês.
CHIRPS_URL_BASE = "https://data.chc.ucsb.edu/products/CHIRPS/v3.0/monthly/latam/tifs"
CHIRPS_NOME_ARQUIVO = "chirps-v3.0.{ano}.{mes:02d}.tif"
CHIRPS_NODATA = -9999.0  # o GeoTIFF não declara nodata; -9999 marca pixels sem estimativa (água)

# --- Malha municipal (polígonos para a estatística zonal do CHIRPS) -----------
# geobr/IPEA, malha de 2022 não simplificada, usada para todo o período
# (registro de decisões, nº 2).
MALHA_ANO = 2022
MALHA_URL = (
    "https://github.com/ipea/geobr_prep_data/releases/download/v2.0.0/"
    f"municipalities_{MALHA_ANO}.parquet"
)

# --- Estações INMET usadas na validação do CHIRPS -----------------------------
ESTACOES_INMET = {
    "A201": 1501402,  # Belém
    "A202": 1502400,  # Castanhal
}

# --- Filtros temáticos --------------------------------------------------------
# SIH: diarreia/gastroenterite (A00–A09) e leptospirose (A27)
CID_DIARREIA = tuple(f"A0{i}" for i in range(10))
CID_LEPTOSPIROSE = ("A27",)

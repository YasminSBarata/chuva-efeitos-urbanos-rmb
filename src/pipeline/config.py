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
# TODO: conferir na API de localidades do IBGE antes de rodar a bronze.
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

# --- Estações INMET usadas na validação do CHIRPS -----------------------------
ESTACOES_INMET = {
    "A201": 1501402,  # Belém
    "A202": 1502400,  # Castanhal
}

# --- Filtros temáticos --------------------------------------------------------
# SIH: diarreia/gastroenterite (A00–A09) e leptospirose (A27)
CID_DIARREIA = tuple(f"A0{i}" for i in range(10))
CID_LEPTOSPIROSE = ("A27",)

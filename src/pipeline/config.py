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

# --- Recorte espacial: 8 municípios da RMB ------------------------------------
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
    1501303: "Barcarena",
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

# --- Coleta (bronze) ----------------------------------------------------------
INMET_URL = "https://portal.inmet.gov.br/uploads/dadoshistoricos/{ano}.zip"
DATASUS_FTP = "ftp.datasus.gov.br"
SINAN_PASTA_FINAL = "/dissemin/publicos/SINAN/DADOS/FINAIS"
SINAN_PASTA_PRELIM = "/dissemin/publicos/SINAN/DADOS/PRELIM"
SIH_PASTA = "/dissemin/publicos/SIHSUS/200801_/Dados"
SIH_MESES_MARGEM = 6  # AIHs de dez/ANO_FIM aparecem em arquivos do ano seguinte
# Base completa 1991–2025, versão 1.1 de 2026-08-06 (a URL fixa a versão).
ATLAS_URL = (
    "https://atlasdigital.mdr.gov.br/arquivos/2026/"
    "BD_Atlas_1991_2025_v1.1_2026.08.06_Consolidado.csv"
)

# --- População municipal (IBGE/SIDRA) -----------------------------------------
# A API devolve JSON; a primeira linha da resposta é o cabeçalho com os rótulos.
# Os anos de cada consulta são fixos (e não "p/all"), para que a resposta não
# mude quando o IBGE publicar anos novos.
SIDRA_URL = "https://apisidra.ibge.gov.br/values/t/{tabela}/n6/{municipios}/v/{variavel}/p/{anos}"
# Anos sem estimativa na tabela 6579: 2007 (Contagem), 2010 e 2022 (Censos), 2023 (não publicada).
POPULACAO_CONSULTAS = {
    "estimativas": {"tabela": 6579, "variavel": 9324,
                    "anos": [a for a in range(ANO_INICIO, ANO_FIM + 1) if a not in (2010, 2022, 2023)]},
    "censo2010": {"tabela": 202, "variavel": 93, "anos": [2010]},
    "censo2022": {"tabela": 4709, "variavel": 93, "anos": [2022]},
}

# --- Silver -------------------------------------------------------------------
# INMET: um mês só é válido com pelo menos esta fração das horas medidas
# (decisão da equipe, 2026-12-03; registro de decisões nº 15).
INMET_FRACAO_MINIMA = 0.9
INMET_FUSO_HORAS = -3  # Belém, UTC−3, sem horário de verão no período

# Atlas: COBRADE de inundação, enxurrada e alagamento, os três tipos citados nas
# hipóteses. "Chuvas intensas" (13214, que o Atlas também põe no grupo hidrológico)
# fica de fora: decisão da equipe em 2026-12-04 (registro de decisões, nº 21).
COBRADE_HIDRO = {"12100": "inundacao", "12200": "enxurrada", "12300": "alagamento"}

# SIH: tipos de AIH contados (1 = principal; 5 = continuação de longa
# permanência). Decisão da equipe em 2026-12-04 (registro de decisões, nº 20).
SIH_IDENT_CONTAR = ("1",)

# --- Gold ---------------------------------------------------------------------
# H3: primeiro ano do segundo período, metade do período, 9 + 8 anos (nº 31).
H3_ANO_CORTE = 2017
# INMET: mínimo de meses válidos por mês do calendário para classificar.
# None = sem mínimo. 🗳️ Pendente: decisão da equipe sobre a A202.
INMET_MIN_BASE = None

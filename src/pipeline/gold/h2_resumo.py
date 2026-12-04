"""Tabela auxiliar de H2: resumo de recorrência, gravidade e taxas por município.

Só contagens, somas e médias descritivas; nenhum teste estatístico.

Saída: data/gold/h2_resumo.parquet

Uso (na raiz do repositório, depois da gold h2):
    python -m src.pipeline.gold h2_resumo
"""

import pandas as pd

from ..config import GOLD
from . import h2
from .h1 import ler

TABELA = "h2_resumo"
SAIDA = GOLD / f"{TABELA}.parquet"
HIPOTESES = ["H2"]
ANALISE_SEGUINTE = h2.ANALISE_SEGUINTE

DICIONARIO = {
    "cod_ibge": ("int32", "Código IBGE do município (7 dígitos)", "h2_impacto_hidrologico"),
    "municipio": ("string", "Nome do município", "h2_impacto_hidrologico"),
    "meses_total": ("int32", "Total de meses avaliados no município", "h2_impacto_hidrologico"),
    "meses_com_desastre": ("int32", "Meses com flag_desastre == 1", "h2_impacto_hidrologico"),
    "meses_recorrentes_3m": ("int32", "Meses com meses_com_desastre_3m > 1", "h2_impacto_hidrologico"),
    "eventos_atlas_total": ("int32", "Total de eventos hidrológicos registados no Atlas", "h2_impacto_hidrologico"),
    "afetados_atlas_total": ("int64", "Total acumulado de desalojados e desabrigados no Atlas", "h2_impacto_hidrologico"),
    "max_afetados_acum_3m": ("int64", "Maior soma de afetados na janela móvel de 3 meses", "h2_impacto_hidrologico"),
    "media_taxa_lepto_sinan_100k": ("float64", "Média mensal da taxa SINAN de leptospirose por 100 mil hab.", "h2_impacto_hidrologico"),
    "media_taxa_diarreia_sih_100k": ("float64", "Média mensal da taxa SIH de diarreia por 100 mil hab.", "h2_impacto_hidrologico"),
    "media_taxa_lepto_sih_100k": ("float64", "Média mensal da taxa SIH de leptospirose por 100 mil hab.", "h2_impacto_hidrologico"),
}


def resumir(df: pd.DataFrame) -> pd.DataFrame:
    """Resume recorrência, gravidade e taxas médias por município."""
    resumo = (
        df.groupby(["cod_ibge", "municipio"], as_index=False)
        .agg(
            meses_total=("ano_mes", "count"),
            meses_com_desastre=("flag_desastre", lambda s: int((s > 0).sum())),
            meses_recorrentes_3m=("meses_com_desastre_3m", lambda s: int((s > 1).sum())),
            eventos_atlas_total=("qtd_eventos_atlas", "sum"),
            afetados_atlas_total=("afetados_atlas", "sum"),
            max_afetados_acum_3m=("afetados_acum_3m", "max"),
            media_taxa_lepto_sinan_100k=("taxa_lepto_sinan_100k", "mean"),
            media_taxa_diarreia_sih_100k=("taxa_diarreia_sih_100k", "mean"),
            media_taxa_lepto_sih_100k=("taxa_lepto_sih_100k", "mean"),
        )
    )
    resumo = resumo.astype(
        {
            "cod_ibge": "int32",
            "municipio": "string",
            "meses_total": "int32",
            "meses_com_desastre": "int32",
            "meses_recorrentes_3m": "int32",
            "eventos_atlas_total": "int32",
            "afetados_atlas_total": "int64",
            "max_afetados_acum_3m": "int64",
        }
    )
    return resumo[list(DICIONARIO)].sort_values(["cod_ibge"]).reset_index(drop=True)


def main() -> None:
    caminho_h2 = GOLD / f"{h2.TABELA}.parquet"
    if not caminho_h2.exists():
        h2.main()
    df = pd.read_parquet(caminho_h2)

    resumo = resumir(df)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    resumo.to_parquet(SAIDA, index=False)
    print(f"Gold H2 resumo: {len(resumo)} linhas × {resumo.shape[1]} colunas → {SAIDA}")
    print(resumo.to_string(index=False))


if __name__ == "__main__":
    main()
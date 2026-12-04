"""Gold da hipótese H2: impacto prolongado vs. pontual de eventos hidrológicos.

H2: quando um desastre tem mais desalojados/desabrigados ou se repete em meses
próximos, os casos de doenças demoram mais para cair do que em episódios
isolados ou leves.

Grão: município × mês (8 × 204 = 1.632 linhas). Junta CHIRPS, Atlas, SINAN, SIH
e população anual, adicionando impacto humano, recorrência em janela móvel de
3 meses e taxas normalizadas por 100 mil hab. no mês t e em t+1, t+2 e t+3.

Saída: data/gold/h2_impacto_hidrologico.parquet

Uso (na raiz do repositório, depois da silver):
    python -m src.pipeline.gold h2
"""

import pandas as pd

from ..config import ANO_FIM, ANO_INICIO, GOLD, MUNICIPIOS_RMB, SILVER
from .h1 import ler

TABELA = "h2_impacto_hidrologico"
SAIDA = GOLD / f"{TABELA}.parquet"
HIPOTESES = ["H2"]
ANALISE_SEGUINTE = (
    "Comparar taxas e persistência nas defasagens (t, t+1, t+2, t+3) de leptospirose "
    "(SINAN/SIH) e diarreia (SIH) entre episódios com maior gravidade (desabrigados/desalojados/"
    "afetados) ou recorrência mensal (meses_com_desastre_3m > 1) vs. eventos pontuais/leves. "
    "Limitações: poucos eventos no Atlas, duração/intensidade semelhantes entre grupos e "
    "possível subnotificação ou atraso de registo."
)

DICIONARIO = {
    "cod_ibge": ("int32", "Código IBGE do município (7 dígitos)", "config.py"),
    "ano_mes": ("string", "Mês de referência, AAAA-MM (mês t)", "grade 2008-01 a 2024-12"),
    "ano": ("int16", "Ano de ano_mes", "derivada"),
    "mes": ("int8", "Mês do calendário de ano_mes (1–12)", "derivada"),
    "chuva_mm": ("float64", "Chuva estimada no mês no município (mm)", "CHIRPS (silver)"),
    "chuva_atipica": ("bool", "Chuva marcada como atípica na silver", "CHIRPS (silver)"),
    "casos_leptospirose": ("int64", "Casos confirmados de leptospirose no mês t", "SINAN (silver)"),
    "casos_atipico": ("bool", "Contagem mensal de leptospirose marcada como atípica na silver", "SINAN (silver)"),
    "internacoes_diarreia": ("int64", "Internações por diarreia/gastroenterite no mês t", "SIH (silver)"),
    "internacoes_leptospirose": ("int64", "Internações por leptospirose no mês t", "SIH (silver)"),
    "diarreia_atipica": ("bool", "Internações por diarreia marcadas como atípicas na silver", "SIH (silver)"),
    "leptospirose_atipica": ("bool", "Internações por leptospirose marcadas como atípicas na silver", "SIH (silver)"),
    "qtd_eventos_atlas": ("int64", "Quantidade de eventos hidrológicos registados no mês", "Atlas (silver)"),
    "desabrigados_atlas": ("int64", "Total de desabrigados nos eventos do mês", "Atlas (silver)"),
    "desalojados_atlas": ("int64", "Total de desalojados nos eventos do mês", "Atlas (silver)"),
    "afetados_atlas": ("int64", "Soma de desabrigados e desalojados no mês", "derivada do Atlas (silver)"),
    "flag_desastre": ("int64", "Indicador (0/1) de ocorrência de evento hidrológico no mês", "derivada de qtd_eventos_atlas"),
    "municipio": ("string", "Nome do município", "config.py"),
    "populacao": ("int64", "População do município no ano de ano_mes", "IBGE/SIDRA (silver)"),
    "origem_populacao": ("string", "Origem da população: estimativa, censo ou interpolacao", "IBGE/SIDRA (silver)"),
    "meses_com_desastre_3m": ("int8", "Quantidade de meses com desastre na janela móvel de 3 meses (t, t-1, t-2)", "derivada de flag_desastre"),
    "afetados_acum_3m": ("int64", "Soma de afetados na janela móvel de 3 meses (t, t-1, t-2)", "derivada de afetados_atlas"),
    "taxa_lepto_sinan_100k": ("float64", "Casos SINAN de leptospirose / população × 100.000 (mês t)", "derivada"),
    "taxa_diarreia_sih_100k": ("float64", "Internações SIH por diarreia / população × 100.000 (mês t)", "derivada"),
    "taxa_lepto_sih_100k": ("float64", "Internações SIH por leptospirose / população × 100.000 (mês t)", "derivada"),
    "taxa_lepto_sinan_100k_lead1": ("float64", "taxa_lepto_sinan_100k no mês seguinte (t+1)", "derivada"),
    "taxa_diarreia_sih_100k_lead1": ("float64", "taxa_diarreia_sih_100k no mês seguinte (t+1)", "derivada"),
    "taxa_lepto_sih_100k_lead1": ("float64", "taxa_lepto_sih_100k no mês seguinte (t+1)", "derivada"),
    "taxa_lepto_sinan_100k_lead2": ("float64", "taxa_lepto_sinan_100k dois meses à frente (t+2)", "derivada"),
    "taxa_diarreia_sih_100k_lead2": ("float64", "taxa_diarreia_sih_100k dois meses à frente (t+2)", "derivada"),
    "taxa_lepto_sih_100k_lead2": ("float64", "taxa_lepto_sih_100k dois meses à frente (t+2)", "derivada"),
    "taxa_lepto_sinan_100k_lead3": ("float64", "taxa_lepto_sinan_100k três meses à frente (t+3)", "derivada"),
    "taxa_diarreia_sih_100k_lead3": ("float64", "taxa_diarreia_sih_100k três meses à frente (t+3)", "derivada"),
    "taxa_lepto_sih_100k_lead3": ("float64", "taxa_lepto_sinan_100k três meses à frente (t+3)", "derivada"),
}


def grade_municipio_mes() -> pd.DataFrame:
    meses = pd.period_range(f"{ANO_INICIO}-01", f"{ANO_FIM}-12", freq="M").strftime("%Y-%m")
    return pd.MultiIndex.from_product(
        [list(MUNICIPIOS_RMB), meses], names=["cod_ibge", "ano_mes"]
    ).to_frame(index=False)


def agregar_atlas() -> pd.DataFrame:
    df = ler("atlas_eventos")
    afetados = (
        df["desabrigados"].fillna(0).astype("int64")
        + df["desalojados"].fillna(0).astype("int64")
    )
    df = df.assign(afetados_evento=afetados)
    agregado = (
        df.groupby(["cod_ibge", "ano_mes"], as_index=False)
        .agg(
            qtd_eventos_atlas=("protocolo", "count"),
            desabrigados_atlas=("desabrigados", lambda s: int(s.fillna(0).sum())),
            desalojados_atlas=("desalojados", lambda s: int(s.fillna(0).sum())),
            afetados_atlas=("afetados_evento", "sum"),
        )
    )
    agregado["flag_desastre"] = (agregado["qtd_eventos_atlas"] > 0).astype("int8")
    return agregado


def adicionar_janelas_e_taxas(df: pd.DataFrame) -> pd.DataFrame:
    df = df.sort_values(["cod_ibge", "ano_mes"]).reset_index(drop=True)
    grp = df.groupby("cod_ibge", sort=False)

    df["meses_com_desastre_3m"] = grp["flag_desastre"].transform(
        lambda s: s.rolling(3, min_periods=1).sum()
    ).astype("int8")
    df["afetados_acum_3m"] = grp["afetados_atlas"].transform(
        lambda s: s.rolling(3, min_periods=1).sum()
    ).astype("int64")

    fator_100k = 100_000.0 / df["populacao"]
    df["taxa_lepto_sinan_100k"] = df["casos_leptospirose"] * fator_100k
    df["taxa_diarreia_sih_100k"] = df["internacoes_diarreia"] * fator_100k
    df["taxa_lepto_sih_100k"] = df["internacoes_leptospirose"] * fator_100k

    for k in (1, 2, 3):
        df[f"taxa_lepto_sinan_100k_lead{k}"] = grp["taxa_lepto_sinan_100k"].shift(-k)
        df[f"taxa_diarreia_sih_100k_lead{k}"] = grp["taxa_diarreia_sih_100k"].shift(-k)
        df[f"taxa_lepto_sih_100k_lead{k}"] = grp["taxa_lepto_sih_100k"].shift(-k)

    return df[list(DICIONARIO)]


def validar(df: pd.DataFrame) -> None:
    esperado = len(MUNICIPIOS_RMB) * (ANO_FIM - ANO_INICIO + 1) * 12
    erros = []
    if len(df) != esperado:
        erros.append(f"esperadas {esperado} linhas, há {len(df)}")
    if df.duplicated(["cod_ibge", "ano_mes"]).any():
        erros.append("chave cod_ibge + ano_mes duplicada")
    if df["chuva_mm"].isna().any():
        erros.append("chuva_mm ausente")
    if df["populacao"].isna().any() or (df["populacao"] <= 0).any():
        erros.append("população ausente ou inválida")
    if erros:
        raise ValueError("validação da gold H2 falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    chirps = ler("chirps_mensal")[
        ["cod_ibge", "ano_mes", "ano", "mes", "chuva_mm", "chuva_atipica"]
    ]
    sinan = ler("sinan_mensal")[
        ["cod_ibge", "ano_mes", "casos_leptospirose", "casos_atipico"]
    ]
    sih = ler("sih_mensal")[
        [
            "cod_ibge",
            "ano_mes",
            "internacoes_diarreia",
            "internacoes_leptospirose",
            "diarreia_atipica",
            "leptospirose_atipica",
        ]
    ]
    pop = ler("populacao_anual")[
        ["cod_ibge", "ano", "populacao", "origem_populacao"]
    ]
    atlas = agregar_atlas()

    base = (
        grade_municipio_mes()
        .merge(chirps, on=["cod_ibge", "ano_mes"], how="left")
        .merge(sinan, on=["cod_ibge", "ano_mes"], how="left")
        .merge(sih, on=["cod_ibge", "ano_mes"], how="left")
        .merge(atlas, on=["cod_ibge", "ano_mes"], how="left")
    )
    base["municipio"] = base["cod_ibge"].map(MUNICIPIOS_RMB).astype("string")
    base["ano"] = base["ano_mes"].str[:4].astype("int16")
    base["mes"] = base["ano_mes"].str[5:].astype("int8")
    base = base.merge(pop, on=["cod_ibge", "ano"], how="left")

    for col in (
        "casos_leptospirose",
        "internacoes_diarreia",
        "internacoes_leptospirose",
        "qtd_eventos_atlas",
        "desabrigados_atlas",
        "desalojados_atlas",
        "afetados_atlas",
        "flag_desastre",
    ):
        base[col] = base[col].fillna(0).astype("int64")

    for flag_col in ("chuva_atipica", "casos_atipico", "diarreia_atipica", "leptospirose_atipica"):
        base[flag_col] = base[flag_col].fillna(False).astype("bool")

    gold_df = adicionar_janelas_e_taxas(base)
    validar(gold_df)

    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    gold_df.to_parquet(SAIDA, index=False)
    print(f"Gold H2: {len(gold_df)} linhas × {gold_df.shape[1]} colunas → {SAIDA}")


if __name__ == "__main__":
    main()
"""Validação do CHIRPS contra o INMET em Belém (A201) e Castanhal (A202), mês a mês (nº 35).

Grão: estação × mês (2 × 204 = 408 linhas). Compara a chuva média do município (CHIRPS)
com a medida na estação. A diferença só existe em mês válido da estação.

Saída: data/gold/validacao_chirps_inmet.parquet.

Uso (na raiz do repositório, depois da silver):
    python -m src.pipeline.gold validacao
"""

import pandas as pd

from ..config import ANO_FIM, ANO_INICIO, ESTACOES_INMET, GOLD
from . import h3
from .faixas import TIPO_FAIXA

TABELA = "validacao_chirps_inmet"
SAIDA = GOLD / f"{TABELA}.parquet"
HIPOTESES = ["H3 inicial (substituída)", "Validação do CHIRPS (usado em H1 a H3)"]
ANALISE_SEGUINTE = (
    "Resumir a concordancia nos meses validos (correlacao, vies, erro absoluto medio e meses extremos em "
    "comum) antes de interpretar as hipóteses que usam o CHIRPS (H1, H2, H3 e a H3 inicial). O CHIRPS e media do municipio e a estacao e um ponto; o CHIRPS "
    "incorpora dados de estacoes, entao as fontes podem nao ser independentes."
)

DICIONARIO = {
    "estacao": ("string", "Código da estação INMET", "config.py"),
    "cod_ibge": ("int32", "Código IBGE do município da estação", "config.py"),
    "municipio": ("string", "Nome do município", "config.py"),
    "ano_mes": ("string", "Mês de referência, AAAA-MM", "silver"),
    "ano": ("int16", "Ano", "silver"),
    "mes": ("int8", "Mês do calendário", "silver"),
    "periodo": ("string", "Período da H3 (nº 31)", "h3_chuva_extrema"),
    "mes_valido": ("bool", "Estação com ao menos 90% das horas medidas (nº 15)", "INMET (silver)"),
    "chuva_inmet_mm": ("float64", "Chuva somada das horas medidas na estação (mm)", "INMET (silver)"),
    "chuva_chirps_mm": ("float64", "Chuva média estimada no município (mm)", "CHIRPS (silver)"),
    "diferenca_mm": ("float64", "chuva_chirps_mm - chuva_inmet_mm; vazio em mês inválido", "derivada"),
    "faixa_inmet": ("category (ordenada)", "Faixa da estação; vazia em mês inválido", "h3_chuva_extrema"),
    "faixa_chirps": ("category (ordenada)", "Faixa do município no CHIRPS", "h3_chuva_extrema"),
}


def comparar(df: pd.DataFrame) -> pd.DataFrame:
    """Junta, por estação × mês, as linhas do INMET e do CHIRPS da tabela mensal de H3."""
    inmet = df[df["fonte"] == "inmet"].rename(columns={"unidade": "estacao", "chuva_mm": "chuva_inmet_mm",
                                                       "chuva_faixa": "faixa_inmet"})
    chirps = df[df["fonte"] == "chirps"].rename(columns={"chuva_mm": "chuva_chirps_mm", "chuva_faixa": "faixa_chirps"})
    r = inmet.merge(chirps[["cod_ibge", "ano_mes", "chuva_chirps_mm", "faixa_chirps"]],
                    on=["cod_ibge", "ano_mes"], how="left", validate="one_to_one")
    r["diferenca_mm"] = (r["chuva_chirps_mm"] - r["chuva_inmet_mm"]).where(r["mes_valido"])
    r = r.astype({"estacao": "string", "faixa_inmet": TIPO_FAIXA, "faixa_chirps": TIPO_FAIXA})
    return r[list(DICIONARIO)].sort_values(["estacao", "ano_mes"]).reset_index(drop=True)


def resumir(df: pd.DataFrame) -> pd.DataFrame:
    """Medidas descritivas de concordância por estação, só nos meses válidos."""
    linhas = {}
    for estacao, g in df[df["mes_valido"]].groupby("estacao"):
        ext_i, ext_c = g["faixa_inmet"].eq("extremo"), g["faixa_chirps"].eq("extremo")
        linhas[estacao] = {
            "meses_validos": len(g),
            "correlacao": g["chuva_chirps_mm"].corr(g["chuva_inmet_mm"]),
            "media_inmet_mm": g["chuva_inmet_mm"].mean(),
            "media_chirps_mm": g["chuva_chirps_mm"].mean(),
            "vies_pct": 100 * g["diferenca_mm"].mean() / g["chuva_inmet_mm"].mean(),
            "erro_abs_medio_mm": g["diferenca_mm"].abs().mean(),
            "extremo_nas_duas": int((ext_i & ext_c).sum()),
            "extremo_so_inmet": int((ext_i & ~ext_c).sum()),
            "extremo_so_chirps": int((~ext_i & ext_c).sum()),
        }
    return pd.DataFrame(linhas).T


def main() -> None:
    df = comparar(h3.montar())
    esperadas = len(ESTACOES_INMET) * (ANO_FIM - ANO_INICIO + 1) * 12
    if len(df) != esperadas or df["chuva_chirps_mm"].isna().any():
        raise ValueError(f"validação: esperadas {esperadas} linhas com CHIRPS, há {len(df)}")
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"Gold validacao: {len(df)} linhas, em {SAIDA}")
    print(resumir(df).T.round(3).to_string())


if __name__ == "__main__":
    main()

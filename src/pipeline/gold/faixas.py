"""Faixas de chuva relativas ao mesmo mês do calendário (registro de decisões, nº 13).

Cada mês é comparado com os 17 valores (2008–2024) do mesmo mês do calendário no
mesmo município, para não confundir "mês extremo" com "estação chuvosa":

    abaixo do normal  chuva <  P25
    normal            P25 ≤ chuva ≤ P75
    acima do normal   P75 < chuva ≤ P90
    extremo           chuva >  P90

Percentis com interpolação linear (padrão do pandas/numpy). Usado por H1 e, depois, H2 e H3.
"""

import pandas as pd

FAIXAS = ["abaixo do normal", "normal", "acima do normal", "extremo"]
TIPO_FAIXA = pd.CategoricalDtype(FAIXAS, ordered=True)


def limites(chuva: pd.Series, grupos: list[pd.Series]) -> pd.DataFrame:
    """P25, P75 e P90 do grupo de cada linha (colunas chuva_p25, chuva_p75, chuva_p90)."""
    agrupado = chuva.groupby(grupos)
    return pd.DataFrame({f"chuva_p{int(q * 100)}": agrupado.transform(lambda s, q=q: s.quantile(q))
                         for q in (0.25, 0.75, 0.90)})


def faixa(chuva: pd.Series, lim: pd.DataFrame) -> pd.Series:
    """Faixa de cada mês, dados os limites da mesma linha."""
    rotulo = pd.Series("normal", index=chuva.index)
    rotulo[chuva < lim["chuva_p25"]] = "abaixo do normal"
    rotulo[(chuva > lim["chuva_p75"]) & (chuva <= lim["chuva_p90"])] = "acima do normal"
    rotulo[chuva > lim["chuva_p90"]] = "extremo"
    return rotulo.where(chuva.notna()).astype(TIPO_FAIXA)

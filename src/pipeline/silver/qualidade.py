"""Marcação de valores atípicos (registro de decisões, nº 22).

Regra de Tukey "extrema": atípico se < Q1 − 3·IQR ou > Q3 + 3·IQR dentro do grupo.
O valor é só marcado, nunca removido nem alterado. Grupos com IQR = 0 não marcam nada
(evita chamar de atípico qualquer caso isolado numa série cheia de zeros).
"""

import pandas as pd

FATOR_IQR = 3.0


def marcar_atipicos(valor: pd.Series, grupos: list[pd.Series]) -> pd.Series:
    """Série booleana: True onde o valor é atípico no seu grupo. Valores ausentes ficam False."""
    agrupado = valor.groupby(grupos)
    q1, q3 = agrupado.transform(lambda s: s.quantile(0.25)), agrupado.transform(lambda s: s.quantile(0.75))
    iqr = q3 - q1
    atipico = (iqr > 0) & ((valor < q1 - FATOR_IQR * iqr) | (valor > q3 + FATOR_IQR * iqr))
    return atipico.fillna(False).astype(bool)

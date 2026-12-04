import pandas as pd

from src.pipeline.gold.faixas import FAIXAS, faixa, limites


def test_faixas_com_17_anos_dao_4_9_2_2():
    # 17 valores distintos do mesmo mês do calendário, como no recorte 2008–2024
    chuva = pd.Series(range(17), dtype=float)
    grupo = pd.Series([1] * 17)
    lim = limites(chuva, [grupo])
    assert faixa(chuva, lim).value_counts()[FAIXAS].tolist() == [4, 9, 2, 2]


def test_limites_inclusivos_e_ausente():
    chuva = pd.Series([10.0, 20.0, 30.0, None])
    lim = pd.DataFrame({"chuva_p25": [10.0] * 4, "chuva_p75": [20.0] * 4, "chuva_p90": [30.0] * 4})
    f = faixa(chuva, lim)
    # P25 e P75 entram em "normal"; P90 entra em "acima do normal"; ausente fica vazio
    assert f.tolist()[:3] == ["normal", "normal", "acima do normal"]
    assert pd.isna(f.iloc[3])

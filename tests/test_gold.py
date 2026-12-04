import pandas as pd

from src.pipeline.gold import h3, validacao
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


def test_h3_mes_invalido_fica_sem_faixa_e_fora_do_calculo():
    df = pd.DataFrame({"unidade": "A", "mes": 1, "chuva_mm": [*map(float, range(17)), 9999.0]})
    df["mes_valido"] = df["chuva_mm"] < 9999
    r = h3.classificar(df)
    assert pd.isna(r["chuva_faixa"].iloc[17]) and r["n_base"].iloc[0] == 17
    assert r["chuva_faixa"].iloc[:17].value_counts()[FAIXAS].tolist() == [4, 9, 2, 2]
    assert h3.classificar(df, min_base=99)["chuva_faixa"].isna().all()


def test_validacao_sem_diferenca_em_mes_invalido():
    base = dict(cod_ibge=1, municipio="B", ano_mes="2008-01", ano=2008, mes=1, periodo="p", chuva_faixa="normal")
    df = pd.DataFrame([{**base, "fonte": "inmet", "unidade": "A201", "chuva_mm": 5.0, "mes_valido": False},
                       {**base, "fonte": "chirps", "unidade": "B", "chuva_mm": 9.0, "mes_valido": True}])
    r = validacao.comparar(df)
    assert len(r) == 1 and r["chuva_chirps_mm"][0] == 9.0 and pd.isna(r["diferenca_mm"][0])

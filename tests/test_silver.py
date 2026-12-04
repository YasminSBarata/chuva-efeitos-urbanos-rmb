"""Testes sem rede das funções puras da silver (design do change silver-fontes, D8)."""

import pandas as pd
import pytest

from src.pipeline.silver import inmet, populacao, sih


# --- INMET -------------------------------------------------------------------

def _horario(registros):
    """registros: lista de (data_utc 'AAAA-MM-DD', hora_utc int, mm ou None)."""
    df = pd.DataFrame(registros, columns=["data", "hora_utc", "precipitacao_mm"])
    df["estacao"] = "A201"
    return df


def test_hora_utc_vira_mes_anterior_em_belem():
    df = _horario([("2015-04-01", 1, 2.0), ("2015-04-01", 3, 5.0)])
    local = inmet.para_horario_local(df)
    assert local["ano_mes"].tolist() == ["2015-03", "2015-04"]


@pytest.mark.parametrize("texto, esperado", [("1200 UTC", 12), ("12:00", 12), ("0000 UTC", 0), ("23:00", 23)])
def test_formatos_de_hora(texto, esperado):
    assert inmet.hora_para_int(pd.Series([texto])).iloc[0] == esperado


def test_mes_valido_e_ausentes_nao_somam():
    # abril de 2015 em Belém: 720 horas; 600 com medição, o resto ausente
    horas = pd.date_range("2015-04-01 03:00", periods=720, freq="h")  # 00:00 local = 03:00 UTC
    mm = [1.0] * 600 + [None] * 120
    df = pd.DataFrame({
        "estacao": "A201",
        "data": horas.strftime("%Y-%m-%d"),
        "hora_utc": horas.hour,
        "precipitacao_mm": mm,
    })
    mensal = inmet.agregar_mensal(inmet.para_horario_local(df))
    linha = mensal[mensal["ano_mes"] == "2015-04"].iloc[0]
    assert linha["horas_validas"] == 600
    assert linha["horas_esperadas"] == 720
    assert linha["chuva_mm"] == pytest.approx(600.0)
    assert not linha["mes_valido"]


def test_mes_completo_e_valido():
    horas = pd.date_range("2015-04-01 03:00", periods=720, freq="h")
    df = pd.DataFrame({"estacao": "A201", "data": horas.strftime("%Y-%m-%d"),
                       "hora_utc": horas.hour, "precipitacao_mm": 0.0})
    linha = inmet.agregar_mensal(inmet.para_horario_local(df)).iloc[0]
    assert linha["mes_valido"]


# --- População ---------------------------------------------------------------

def test_2023_interpolado_entre_2022_e_2024():
    base = pd.DataFrame({
        "cod_ibge": [1501402] * 2,
        "ano": [2022, 2024],
        "populacao": [1_303_403, 1_398_531],
        "origem_populacao": ["censo", "estimativa"],
    })
    serie = populacao.interpolar_faltantes(base, anos=range(2022, 2025))
    linha = serie[serie["ano"] == 2023].iloc[0]
    assert linha["populacao"] == round((1_303_403 + 1_398_531) / 2)
    assert linha["origem_populacao"] == "interpolacao"
    assert len(serie) == 3


# --- SIH ---------------------------------------------------------------------

@pytest.mark.parametrize("cid, grupo", [
    ("A09", "diarreia"), ("A090", "diarreia"), ("A00", "diarreia"), ("A084", "diarreia"),
    ("A27", "leptospirose"), ("A279", "leptospirose"),
    ("A10", None), ("J18", None), ("", None),
])
def test_classificacao_cid(cid, grupo):
    resultado = sih.classificar_cid(pd.Series([cid])).iloc[0]
    if grupo is None:
        assert pd.isna(resultado)
    else:
        assert resultado == grupo


# --- Atípicos ----------------------------------------------------------------

from src.pipeline.silver.qualidade import marcar_atipicos


def test_atipico_so_o_valor_extremo_do_grupo():
    # mesmo valor (300) é atípico no grupo a (valores ~10) e normal no grupo b (valores ~300)
    valor = pd.Series([10, 11, 12, 13, 12, 300, 290, 300, 310, 305, 295, 300])
    grupo = pd.Series(["a"] * 6 + ["b"] * 6)
    assert marcar_atipicos(valor, [grupo]).tolist() == [False] * 5 + [True] + [False] * 6


def test_iqr_zero_nao_marca_e_ausente_fica_falso():
    valor = pd.Series([0, 0, 0, 0, 0, 0, 0, 0, 3, None])
    assert not marcar_atipicos(valor, [pd.Series(["a"] * 10)]).any()

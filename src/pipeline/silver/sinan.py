"""Silver do SINAN: casos confirmados de leptospirose por município de residência e mês.

Filtros, nesta ordem (registro de decisões, nº 19):
residência na RMB → CLASSI_FIN == 1 (confirmado) → NDUPLIC_N != 2 (duplicidade)
→ mês de DT_SIN_PRI (primeiros sintomas) entre 2008-01 e 2024-12.
Meses sem caso entram com 0, para a tabela ter todos os 8 × 204 município × mês.

Saída: data/silver/sinan_mensal.parquet.

Uso (na raiz do repositório, depois da bronze):
    .venv/bin/python -m src.pipeline.silver.sinan
"""

import pandas as pd

from ..config import ANO_FIM, ANO_INICIO, BRONZE, MUNICIPIOS_RMB, MUNICIPIOS_RMB_6, SILVER
from .dbc import ler_dbc
from .qualidade import marcar_atipicos

PASTA = BRONZE / "sinan"
SAIDA = SILVER / "sinan_mensal.parquet"
COLUNAS = ["ID_MN_RESI", "DT_SIN_PRI", "CLASSI_FIN", "NDUPLIC_N"]
DE_6_PARA_7 = {str(c6): c7 for c7, c6 in zip(MUNICIPIOS_RMB, MUNICIPIOS_RMB_6)}


def grade_municipio_mes() -> pd.DataFrame:
    meses = pd.period_range(f"{ANO_INICIO}-01", f"{ANO_FIM}-12", freq="M").strftime("%Y-%m")
    return pd.MultiIndex.from_product([list(MUNICIPIOS_RMB), meses], names=["cod_ibge", "ano_mes"]).to_frame(index=False)


def filtrar(df: pd.DataFrame, relatorio: dict) -> pd.DataFrame:
    def passo(nome, mascara):
        nonlocal df
        relatorio[nome] = relatorio.get(nome, 0) + int((~mascara).sum())
        df = df[mascara]

    relatorio["notificacoes_lidas"] = relatorio.get("notificacoes_lidas", 0) + len(df)
    passo("fora_da_rmb", df["ID_MN_RESI"].isin(DE_6_PARA_7))
    passo("nao_confirmado", df["CLASSI_FIN"] == "1")
    passo("duplicidade", df["NDUPLIC_N"] != "2")
    data = pd.to_datetime(df["DT_SIN_PRI"], format="%Y%m%d", errors="coerce")
    passo("data_sintomas_invalida", data.notna())
    data = pd.to_datetime(df["DT_SIN_PRI"], format="%Y%m%d")
    passo("sintomas_fora_do_periodo", data.dt.year.between(ANO_INICIO, ANO_FIM))
    data = pd.to_datetime(df["DT_SIN_PRI"], format="%Y%m%d")
    return pd.DataFrame({"cod_ibge": df["ID_MN_RESI"].map(DE_6_PARA_7), "ano_mes": data.dt.strftime("%Y-%m")})


def validar(df: pd.DataFrame) -> None:
    erros = []
    esperado = len(MUNICIPIOS_RMB) * (ANO_FIM - ANO_INICIO + 1) * 12
    if len(df) != esperado:
        erros.append(f"esperadas {esperado} linhas, há {len(df)}")
    if df.duplicated(["cod_ibge", "ano_mes"]).any():
        erros.append("chave cod_ibge + ano_mes duplicada")
    if df["casos_leptospirose"].isna().any() or (df["casos_leptospirose"] < 0).any():
        erros.append("contagem ausente ou negativa")
    if erros:
        raise ValueError("validação da silver do SINAN falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    relatorio, casos, ano_anterior = {}, [], {}
    for ano in range(ANO_INICIO, ANO_FIM + 1):
        caminho = PASTA / f"LEPTBR{ano % 100:02d}.dbc"
        if not caminho.exists():
            raise FileNotFoundError(f"{caminho} não existe: rode antes a bronze do SINAN")
        c = filtrar(ler_dbc(caminho, COLUNAS), relatorio)
        ano_anterior[caminho.name] = int((c["ano_mes"].str[:4].astype(int) < ano).sum())
        casos.append(c)
    casos = pd.concat(casos, ignore_index=True)

    contagem = casos.groupby(["cod_ibge", "ano_mes"]).size().rename("casos_leptospirose").reset_index()
    df = grade_municipio_mes().merge(contagem, on=["cod_ibge", "ano_mes"], how="left")
    df["casos_leptospirose"] = df["casos_leptospirose"].fillna(0)
    df["municipio"] = df["cod_ibge"].map(MUNICIPIOS_RMB)
    df["ano"], df["mes"] = df["ano_mes"].str[:4].astype(int), df["ano_mes"].str[5:].astype(int)
    df = df.astype({"cod_ibge": "int32", "municipio": "string", "ano_mes": "string", "ano": "int16",
                    "mes": "int8", "casos_leptospirose": "int32"})
    df["casos_atipico"] = marcar_atipicos(df["casos_leptospirose"], [df["cod_ibge"], df["ano"]])  # nº 22
    df = df[["cod_ibge", "municipio", "ano_mes", "ano", "mes", "casos_leptospirose", "casos_atipico"]]
    df = df.sort_values(["cod_ibge", "ano_mes"]).reset_index(drop=True)

    validar(df)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"SINAN silver: {len(df)} linhas × {df.shape[1]} colunas -> {SAIDA}")
    print(f"  filtros (notificações removidas em cada passo): {relatorio}")
    print(f"  casos confirmados: {int(df['casos_leptospirose'].sum())}; meses com 0 caso: {int((df['casos_leptospirose'] == 0).sum())}")
    print(f"  casos com sintomas no ano anterior ao do arquivo: {ano_anterior}")
    print(f"  meses com casos atípicos (mesmo ano): {int(df['casos_atipico'].sum())}")


if __name__ == "__main__":
    main()

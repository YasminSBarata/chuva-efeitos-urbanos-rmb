"""Silver do SIH: internações SUS por diarreia (A00–A09) e leptospirose (A27).

Por município de residência e mês de internação (registro de decisões, nº 8 e 20):
residência na RMB → CID do diagnóstico principal → IDENT em SIH_IDENT_CONTAR
→ uma linha por N_AIH → mês de DT_INTER entre 2008-01 e 2024-12.
O mês vem da data de internação, não do arquivo (competência); por isso os arquivos
de 2025 da bronze entram para completar internações de 2024 apresentadas depois.

Saída: data/silver/sih_mensal.parquet (8 × 204 linhas, meses sem internação = 0).

Uso (na raiz do repositório, depois da bronze):
    .venv/bin/python -m src.pipeline.silver.sih
"""

import pandas as pd

from ..config import ANO_FIM, ANO_INICIO, BRONZE, CID_DIARREIA, CID_LEPTOSPIROSE, SILVER, SIH_IDENT_CONTAR
from .dbc import ler_dbc
from .qualidade import marcar_atipicos
from .sinan import DE_6_PARA_7, grade_municipio_mes
from ..config import MUNICIPIOS_RMB

PASTA = BRONZE / "sih"
SAIDA = SILVER / "sih_mensal.parquet"
COLUNAS = ["N_AIH", "IDENT", "MUNIC_RES", "DT_INTER", "DIAG_PRINC"]


def classificar_cid(cid: pd.Series) -> pd.Series:
    """'diarreia', 'leptospirose' ou None, pelos 3 primeiros caracteres do CID-10."""
    tres = cid.astype("string").str.strip().str.upper().str[:3]
    grupo = pd.Series(None, index=cid.index, dtype="object")
    grupo[tres.isin(CID_DIARREIA)] = "diarreia"
    grupo[tres.isin(CID_LEPTOSPIROSE)] = "leptospirose"
    return grupo


def ler_arquivos(relatorio: dict) -> pd.DataFrame:
    arquivos = sorted(PASTA.glob("RDPA*.dbc"))
    if len(arquivos) < (ANO_FIM - ANO_INICIO + 1) * 12:
        raise FileNotFoundError(f"só {len(arquivos)} arquivos em {PASTA}: rode antes a bronze do SIH")
    partes = []
    for caminho in arquivos:
        df = ler_dbc(caminho, COLUNAS)
        relatorio["aihs_lidas"] += len(df)
        df = df[df["MUNIC_RES"].isin(DE_6_PARA_7)]
        df = df.assign(grupo=classificar_cid(df["DIAG_PRINC"])).dropna(subset=["grupo"])
        df["arquivo"] = caminho.stem
        partes.append(df)
    return pd.concat(partes, ignore_index=True)


def validar(df: pd.DataFrame) -> None:
    erros = []
    esperado = len(MUNICIPIOS_RMB) * (ANO_FIM - ANO_INICIO + 1) * 12
    if len(df) != esperado:
        erros.append(f"esperadas {esperado} linhas, há {len(df)}")
    if df.duplicated(["cod_ibge", "ano_mes"]).any():
        erros.append("chave cod_ibge + ano_mes duplicada")
    for c in ("internacoes_diarreia", "internacoes_leptospirose"):
        if df[c].isna().any() or (df[c] < 0).any():
            erros.append(f"{c} ausente ou negativa")
    if erros:
        raise ValueError("validação da silver do SIH falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    relatorio = {"aihs_lidas": 0}
    df = ler_arquivos(relatorio)
    relatorio["rmb_com_cid_do_estudo"] = len(df)
    relatorio["ident_por_valor"] = df["IDENT"].value_counts().to_dict()

    df = df[df["IDENT"].isin(SIH_IDENT_CONTAR)]
    dup = df.duplicated("N_AIH", keep="first")
    relatorio["n_aih_duplicado"] = int(dup.sum())
    df = df[~dup]

    data = pd.to_datetime(df["DT_INTER"], format="%Y%m%d", errors="coerce")
    relatorio["data_internacao_invalida"] = int(data.isna().sum())
    df, data = df[data.notna()], data[data.notna()]
    no_periodo = data.dt.year.between(ANO_INICIO, ANO_FIM)
    relatorio["internacao_fora_do_periodo"] = int((~no_periodo).sum())
    df, data = df[no_periodo], data[no_periodo]
    relatorio["internacoes_2024_de_arquivos_2025"] = int(((data.dt.year == 2024) & df["arquivo"].str.startswith("RDPA25")).sum())

    casos = pd.DataFrame({"cod_ibge": df["MUNIC_RES"].map(DE_6_PARA_7), "ano_mes": data.dt.strftime("%Y-%m"),
                          "grupo": df["grupo"]})
    contagem = (casos.groupby(["cod_ibge", "ano_mes", "grupo"]).size().unstack("grupo")
                .reindex(columns=["diarreia", "leptospirose"]).add_prefix("internacoes_").reset_index())
    saida = grade_municipio_mes().merge(contagem, on=["cod_ibge", "ano_mes"], how="left").fillna(
        {"internacoes_diarreia": 0, "internacoes_leptospirose": 0})
    saida["municipio"] = saida["cod_ibge"].map(MUNICIPIOS_RMB)
    saida["ano"], saida["mes"] = saida["ano_mes"].str[:4].astype(int), saida["ano_mes"].str[5:].astype(int)
    saida = saida.astype({"cod_ibge": "int32", "municipio": "string", "ano_mes": "string", "ano": "int16", "mes": "int8",
                          "internacoes_diarreia": "int32", "internacoes_leptospirose": "int32"})
    for grupo in ("diarreia", "leptospirose"):  # nº 22
        saida[f"{grupo}_atipica"] = marcar_atipicos(saida[f"internacoes_{grupo}"], [saida["cod_ibge"], saida["ano"]])
    saida = saida[["cod_ibge", "municipio", "ano_mes", "ano", "mes", "internacoes_diarreia", "internacoes_leptospirose",
                   "diarreia_atipica", "leptospirose_atipica"]]
    saida = saida.sort_values(["cod_ibge", "ano_mes"]).reset_index(drop=True)

    validar(saida)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    saida.to_parquet(SAIDA, index=False)
    print(f"SIH silver: {len(saida)} linhas × {saida.shape[1]} colunas -> {SAIDA}")
    for k, v in relatorio.items():
        print(f"  {k}: {v}")
    print(f"  internações: diarreia {int(saida['internacoes_diarreia'].sum())}, "
          f"leptospirose {int(saida['internacoes_leptospirose'].sum())}")
    print(f"  meses atípicos (mesmo ano): diarreia {int(saida['diarreia_atipica'].sum())}, "
          f"leptospirose {int(saida['leptospirose_atipica'].sum())}")


if __name__ == "__main__":
    main()

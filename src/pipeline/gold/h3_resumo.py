"""Tabela auxiliar da H3 inicial (substituída, nº 41): meses avaliados e extremos por fonte × unidade × período.

Só contagens e proporções; nenhum teste estatístico.
"""

import pandas as pd

from ..config import GOLD
from . import h3

TABELA = "h3_resumo"
SAIDA = GOLD / f"{TABELA}.parquet"
HIPOTESES = ["H3 inicial (substituída)"]
ANALISE_SEGUINTE = h3.ANALISE_SEGUINTE

DICIONARIO = {
    "fonte": ("string", "chirps ou inmet", "gold"),
    "unidade": ("string", "Município, estação ou RMB (soma dos municípios, só CHIRPS)", "gold"),
    "periodo": ("string", "Período da H3 (nº 31)", "gold"),
    "meses_avaliados": ("int32", "Meses com faixa (na RMB, município × mês)", "h3_chuva_extrema"),
    "meses_extremo": ("int32", "Meses na faixa extremo", "h3_chuva_extrema"),
    "prop_extremo": ("float64", "meses_extremo / meses_avaliados", "derivada"),
    "meses_invalidos": ("int32", "Meses sem medição suficiente (0 no CHIRPS)", "h3_chuva_extrema"),
}


def resumir(df: pd.DataFrame) -> pd.DataFrame:
    rmb = df[df["fonte"] == "chirps"].assign(unidade="RMB")
    base = pd.concat([df, rmb]).assign(
        meses_avaliados=lambda d: d["chuva_faixa"].notna(),
        meses_extremo=lambda d: d["chuva_faixa"].eq("extremo"),
        meses_invalidos=lambda d: ~d["mes_valido"])
    contagens = ["meses_avaliados", "meses_extremo", "meses_invalidos"]
    r = base.groupby(["fonte", "unidade", "periodo"], as_index=False)[contagens].sum()
    r = r.astype({"fonte": "string", "unidade": "string", "periodo": "string", **{c: "int32" for c in contagens}})
    r["prop_extremo"] = r["meses_extremo"] / r["meses_avaliados"].where(r["meses_avaliados"] > 0)
    return r[list(DICIONARIO)]


def main() -> None:
    df = resumir(h3.montar())
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"Gold H3 resumo: {len(df)} linhas, em {SAIDA}")


if __name__ == "__main__":
    main()

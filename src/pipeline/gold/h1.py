"""Gold de H1: alagamento registrado × leptospirose, dentro da mesma faixa de chuva.

H1 (versão revisada): dentro das faixas "acima do normal" e "extremo", a taxa de
leptospirose em t ou t+1 é maior nos meses com registro de alagamento, inundação ou
enxurrada no Atlas do que nos meses sem registro.

Grão: município × mês (8 × 204 = 1.632 linhas). Junta, pela chave cod_ibge + ano_mes:
- CHIRPS (chuva_mm) → faixa de chuva do mesmo mês do calendário (nº 13);
- Atlas (eventos) → contagem de eventos no mês e indicador sim/não (nº 25);
- SINAN (casos) + população do ano → taxa por 100 mil hab. (nº 26);
- a mesma taxa no mês seguinte, t+1, do mesmo município (nº 27).

A gold não compara os grupos (isso é a análise, fora do escopo); ela só relata
quantos meses caem em cada grupo, para a regra "menos de 5 eventos = inconclusivo".

Saída: data/gold/h1_alagamento_leptospirose.parquet.

Uso (na raiz do repositório, depois da silver):
    .venv/bin/python -m src.pipeline.gold.h1
"""

import pandas as pd

from ..config import ANO_FIM, ANO_INICIO, GOLD, MUNICIPIOS_RMB, SILVER
from .faixas import FAIXAS, faixa, limites

TABELA = "h1_alagamento_leptospirose"
SAIDA = GOLD / f"{TABELA}.parquet"
HIPOTESES = ["H1"]
ANALISE_SEGUINTE = (
    "Dentro de cada chuva_faixa (foco em 'acima do normal' e 'extremo'), comparar "
    "lepto_taxa_100mil e lepto_taxa_100mil_t1 entre meses com tem_desastre_hidro = True e = False. "
    "Inconclusiva se algum grupo comparado tiver menos de 5 meses com desastre."
)
MINIMO_EVENTOS = 5  # regra da revisão das hipóteses (README) e do nº 16

# Dicionário de dados: coluna → (tipo, descrição, origem)
DICIONARIO = {
    "cod_ibge": ("int32", "Código IBGE do município (7 dígitos)", "config.py"),
    "municipio": ("string", "Nome do município", "config.py"),
    "ano_mes": ("string", "Mês de referência, AAAA-MM (mês t)", "grade 2008-01 a 2024-12"),
    "ano": ("int16", "Ano de ano_mes", "derivada"),
    "mes": ("int8", "Mês do calendário de ano_mes (1–12)", "derivada"),
    "chuva_mm": ("float64", "Chuva estimada no mês, média no município ponderada pela fração do pixel (mm)", "CHIRPS (silver)"),
    "chuva_p25": ("float64", "P25 da chuva do mesmo mês do calendário no município, 2008–2024 (mm)", "derivada de chuva_mm (nº 13)"),
    "chuva_p75": ("float64", "P75 da chuva do mesmo mês do calendário no município, 2008–2024 (mm)", "derivada de chuva_mm (nº 13)"),
    "chuva_p90": ("float64", "P90 da chuva do mesmo mês do calendário no município, 2008–2024 (mm)", "derivada de chuva_mm (nº 13)"),
    "chuva_faixa": ("category (ordenada)", "Faixa da chuva: abaixo do normal (< P25), normal (P25–P75), acima do normal (P75–P90], extremo (> P90)", "derivada (nº 13)"),
    "chuva_atipica": ("bool", "Chuva marcada como atípica na silver (Tukey 3·IQR, mesmo mês do calendário)", "CHIRPS (silver, nº 22)"),
    "n_desastres_hidro": ("int16", "Eventos de alagamento, inundação ou enxurrada com data do evento no mês", "Atlas (silver, nº 21 e 25)"),
    "tem_desastre_hidro": ("bool", "Há pelo menos um evento hidrológico registrado no mês", "derivada de n_desastres_hidro"),
    "populacao": ("int64", "População do município no ano de ano_mes", "IBGE/SIDRA (silver, nº 14 e 26)"),
    "origem_populacao": ("string", "Origem da população: estimativa, censo ou interpolada", "IBGE/SIDRA (silver)"),
    "casos_leptospirose": ("int32", "Casos confirmados de leptospirose com primeiros sintomas no mês t", "SINAN (silver, nº 19)"),
    "casos_atipico": ("bool", "Contagem do mês t marcada como atípica na silver (Tukey 3·IQR, mesmo ano)", "SINAN (silver, nº 22)"),
    "lepto_taxa_100mil": ("float64", "casos_leptospirose / populacao × 100.000 (mês t)", "derivada (nº 26)"),
    "casos_leptospirose_t1": ("Int32", "Casos confirmados no mês seguinte (t+1) no mesmo município; vazio em 2024-12", "derivada (nº 27)"),
    "lepto_taxa_100mil_t1": ("float64", "Taxa por 100 mil hab. no mês t+1 (população do ano de t+1); vazio em 2024-12", "derivada (nº 27)"),
}


def ler(nome: str) -> pd.DataFrame:
    caminho = SILVER / f"{nome}.parquet"
    if not caminho.exists():
        raise FileNotFoundError(f"{caminho} não existe: rode antes a silver")
    return pd.read_parquet(caminho)


def montar() -> tuple[pd.DataFrame, dict]:
    relatorio = {}
    chirps, sinan = ler("chirps_mensal"), ler("sinan_mensal")
    atlas, pop = ler("atlas_eventos"), ler("populacao_anual")

    chave = ["cod_ibge", "ano_mes"]
    # Base: CHIRPS. Junção 1:1 com o SINAN; validate garante que nenhuma chave se repete.
    df = chirps[chave + ["municipio", "ano", "mes", "chuva_mm", "chuva_atipica"]].merge(
        sinan[chave + ["casos_leptospirose", "casos_atipico"]], on=chave, how="outer",
        validate="one_to_one", indicator=True)
    relatorio["chaves_so_num_lado_chirps_sinan"] = int((df.pop("_merge") != "both").sum())

    # Faixas de chuva (nº 13)
    lim = limites(df["chuva_mm"], [df["cod_ibge"], df["mes"]])
    df = pd.concat([df, lim], axis=1)
    df["chuva_faixa"] = faixa(df["chuva_mm"], lim)

    # Atlas: eventos → município × mês (nº 25)
    eventos = atlas.groupby(chave).size().rename("n_desastres_hidro").reset_index()
    relatorio["eventos_atlas"] = len(atlas)
    relatorio["meses_com_mais_de_um_evento"] = int((eventos["n_desastres_hidro"] > 1).sum())
    df = df.merge(eventos, on=chave, how="left", validate="one_to_one")
    df["n_desastres_hidro"] = df["n_desastres_hidro"].fillna(0)
    df["tem_desastre_hidro"] = df["n_desastres_hidro"] > 0

    # População do ano → taxa (nº 26)
    df = df.merge(pop[["cod_ibge", "ano", "populacao", "origem_populacao"]], on=["cod_ibge", "ano"],
                  how="left", validate="many_to_one")
    df["lepto_taxa_100mil"] = df["casos_leptospirose"] / df["populacao"] * 100_000

    # Mês seguinte no mesmo município (nº 27)
    df = df.sort_values(chave).reset_index(drop=True)
    seguinte = df.groupby("cod_ibge")[["ano_mes", "casos_leptospirose", "lepto_taxa_100mil"]].shift(-1)
    esperado = (pd.PeriodIndex(df["ano_mes"], freq="M") + 1).strftime("%Y-%m")
    relatorio["t1_que_nao_e_o_mes_seguinte"] = int((seguinte["ano_mes"].notna() & (seguinte["ano_mes"] != esperado)).sum())
    df["casos_leptospirose_t1"] = seguinte["casos_leptospirose"]
    df["lepto_taxa_100mil_t1"] = seguinte["lepto_taxa_100mil"]

    df = df.astype({"cod_ibge": "int32", "municipio": "string", "ano_mes": "string", "ano": "int16", "mes": "int8",
                    "n_desastres_hidro": "int16", "populacao": "int64", "origem_populacao": "string",
                    "casos_leptospirose": "int32", "casos_leptospirose_t1": "Int32"})
    return df[list(DICIONARIO)], relatorio


def validar(df: pd.DataFrame, relatorio: dict) -> None:
    erros = []
    meses = (ANO_FIM - ANO_INICIO + 1) * 12
    if len(df) != len(MUNICIPIOS_RMB) * meses:
        erros.append(f"esperadas {len(MUNICIPIOS_RMB) * meses} linhas, há {len(df)}")
    if df.duplicated(["cod_ibge", "ano_mes"]).any():
        erros.append("chave cod_ibge + ano_mes duplicada")
    if relatorio["chaves_so_num_lado_chirps_sinan"]:
        erros.append("CHIRPS e SINAN não têm as mesmas chaves")
    if relatorio["t1_que_nao_e_o_mes_seguinte"]:
        erros.append("t+1 não aponta para o mês seguinte")
    obrigatorias = [c for c in DICIONARIO if not c.endswith("_t1")]
    if vazias := [c for c in obrigatorias if df[c].isna().any()]:
        erros.append(f"colunas com ausentes: {vazias}")
    t1_vazio = df["lepto_taxa_100mil_t1"].isna()
    if set(df.loc[t1_vazio, "ano_mes"]) != {f"{ANO_FIM}-12"} or t1_vazio.sum() != len(MUNICIPIOS_RMB):
        erros.append("t+1 vazio fora de dez do último ano")
    if int(df["n_desastres_hidro"].sum()) != relatorio["eventos_atlas"]:
        erros.append("eventos do Atlas perdidos ou duplicados na junção")
    if (df["populacao"] <= 0).any() or (df["lepto_taxa_100mil"] < 0).any():
        erros.append("população não positiva ou taxa negativa")
    if erros:
        raise ValueError("validação da gold de H1 falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    df, relatorio = montar()
    validar(df, relatorio)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"Gold H1: {len(df)} linhas × {df.shape[1]} colunas -> {SAIDA}")
    print(f"  junção: {relatorio}")

    # Verificação do nº 13: meses por faixa em cada município × mês do calendário
    por_grupo = df.groupby(["cod_ibge", "mes"])["chuva_faixa"].value_counts().unstack()[FAIXAS]
    print(f"  meses por faixa em cada município × mês do calendário (mín–máx de {len(por_grupo)} grupos):")
    for f in FAIXAS:
        print(f"    {f}: {por_grupo[f].min()}–{por_grupo[f].max()}")

    # Tamanho dos grupos de H1 (só contagens; a comparação das taxas é a análise seguinte)
    grupos = pd.crosstab(df["chuva_faixa"], df["tem_desastre_hidro"].map({True: "com desastre", False: "sem desastre"}))
    print("  meses por faixa de chuva × registro de desastre:")
    print("    " + grupos.to_string().replace("\n", "\n    "))
    poucos = [f for f in ("acima do normal", "extremo") if grupos.get("com desastre", pd.Series()).get(f, 0) < MINIMO_EVENTOS]
    if poucos:
        print(f"  aviso: menos de {MINIMO_EVENTOS} meses com desastre em: {', '.join(poucos)} "
              "(pela regra da revisão, H1 ficaria inconclusiva nessas faixas)")


if __name__ == "__main__":
    main()

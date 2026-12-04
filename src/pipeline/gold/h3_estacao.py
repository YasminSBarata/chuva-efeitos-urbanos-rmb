"""Gold de H3: estação chuvosa acima do normal × leptospirose no ano.

H3 (desde 2026-12-04, nº 41; antes era a hipótese reserva H4, nº 37–40): anos em que a estação chuvosa foi acima do normal têm mais casos de
leptospirose no total.

Grão: município × ano (8 × 17 = 136 linhas). Junta, pela chave cod_ibge + ano:
- CHIRPS: chuva somada de janeiro a maio do ano (estação chuvosa, nº 37) e a faixa
  dessa soma comparada com os 17 anos do mesmo município (nº 38);
- SINAN: casos confirmados somados no ano civil (nº 39);
- população do ano → taxa por 100 mil hab. (como no nº 26).

A gold não compara os grupos (isso é a análise, fora do escopo); ela só relata
quantos município × ano caem em cada grupo, para a regra "menos de 5 = inconclusivo".

Saída: data/gold/h3_estacao_chuvosa_leptospirose.parquet.

Uso (na raiz do repositório, depois da silver):
    .venv/bin/python -m src.pipeline.gold h3_estacao
"""

import pandas as pd

from ..config import ANO_FIM, ANO_INICIO, GOLD, MUNICIPIOS_RMB, SILVER
from .faixas import FAIXAS, faixa, limites

TABELA = "h3_estacao_chuvosa_leptospirose"
SAIDA = GOLD / f"{TABELA}.parquet"
HIPOTESES = ["H3"]
ANALISE_SEGUINTE = (
    "Por município (e com todos juntos), correlação de Spearman entre chuva_estacao_mm e "
    "lepto_taxa_100mil_ano; complementar: comparar lepto_taxa_100mil_ano entre anos com "
    "estacao_acima_normal = True e = False. Inconclusiva se o grupo de anos acima do normal "
    "tiver menos de 5 município × ano com caso."
)
MESES_ESTACAO = range(1, 6)  # janeiro a maio (nº 37)
MINIMO_EVENTOS = 5  # regra da revisão das hipóteses (README)

# Dicionário de dados: coluna → (tipo, descrição, origem)
DICIONARIO = {
    "cod_ibge": ("int32", "Código IBGE do município (7 dígitos)", "config.py"),
    "municipio": ("string", "Nome do município", "config.py"),
    "ano": ("int16", "Ano civil de referência", "grade 2008 a 2024"),
    "chuva_estacao_mm": ("float64", "Chuva estimada somada de janeiro a maio do ano (mm)", "CHIRPS (silver), nº 37"),
    "chuva_estacao_p25": ("float64", "P25 de chuva_estacao_mm nos 17 anos do município (mm)", "derivada (nº 38)"),
    "chuva_estacao_p75": ("float64", "P75 de chuva_estacao_mm nos 17 anos do município (mm)", "derivada (nº 38)"),
    "chuva_estacao_p90": ("float64", "P90 de chuva_estacao_mm nos 17 anos do município (mm)", "derivada (nº 38)"),
    "chuva_estacao_faixa": ("category (ordenada)", "Faixa da estação: abaixo do normal (< P25), normal (P25–P75), acima do normal (P75–P90], extremo (> P90)", "derivada (nº 38)"),
    "estacao_acima_normal": ("bool", "chuva_estacao_faixa é 'acima do normal' ou 'extremo' (grupo da comparação de H3)", "derivada (nº 38)"),
    "populacao": ("int64", "População do município no ano", "IBGE/SIDRA (silver, nº 14)"),
    "origem_populacao": ("string", "Origem da população: estimativa, censo ou interpolada", "IBGE/SIDRA (silver)"),
    "lepto_casos_ano": ("int32", "Casos confirmados de leptospirose com primeiros sintomas no ano civil", "SINAN (silver, nº 19 e 39)"),
    "lepto_taxa_100mil_ano": ("float64", "lepto_casos_ano / populacao × 100.000", "derivada (nº 39)"),
}


def ler(nome: str) -> pd.DataFrame:
    caminho = SILVER / f"{nome}.parquet"
    if not caminho.exists():
        raise FileNotFoundError(f"{caminho} não existe: rode antes a silver")
    return pd.read_parquet(caminho)


def montar() -> tuple[pd.DataFrame, dict]:
    relatorio = {}
    chirps, sinan, pop = ler("chirps_mensal"), ler("sinan_mensal"), ler("populacao_anual")
    chave = ["cod_ibge", "ano"]

    # Estação chuvosa: soma de jan–mai (nº 37); exige os 5 meses de cada ano
    estacao = chirps[chirps["mes"].isin(MESES_ESTACAO)]
    relatorio["meses_estacao_por_ano"] = sorted(estacao.groupby(chave).size().unique().tolist())
    chuva = estacao.groupby(chave).agg(municipio=("municipio", "first"), chuva_estacao_mm=("chuva_mm", "sum")).reset_index()

    # Faixa da estação entre os 17 anos do mesmo município (nº 38)
    lim = limites(chuva["chuva_estacao_mm"], [chuva["cod_ibge"]])
    chuva["chuva_estacao_faixa"] = faixa(chuva["chuva_estacao_mm"], lim)
    chuva = pd.concat([chuva, lim.rename(columns=lambda c: c.replace("chuva_", "chuva_estacao_"))], axis=1)
    chuva["estacao_acima_normal"] = chuva["chuva_estacao_faixa"].isin(["acima do normal", "extremo"])

    # Casos no ano civil (nº 39)
    casos = sinan.groupby(chave)["casos_leptospirose"].sum().rename("lepto_casos_ano").reset_index()
    relatorio["casos_silver"] = int(sinan["casos_leptospirose"].sum())

    df = chuva.merge(casos, on=chave, how="outer", validate="one_to_one", indicator=True)
    relatorio["chaves_so_num_lado_chirps_sinan"] = int((df.pop("_merge") != "both").sum())
    df = df.merge(pop[chave + ["populacao", "origem_populacao"]], on=chave, how="left", validate="one_to_one")
    df["lepto_taxa_100mil_ano"] = df["lepto_casos_ano"] / df["populacao"] * 100_000

    df = df.astype({"cod_ibge": "int32", "municipio": "string", "ano": "int16", "populacao": "int64",
                    "origem_populacao": "string", "lepto_casos_ano": "int32"})
    return df.sort_values(chave).reset_index(drop=True)[list(DICIONARIO)], relatorio


def validar(df: pd.DataFrame, relatorio: dict) -> None:
    erros = []
    anos = ANO_FIM - ANO_INICIO + 1
    if len(df) != len(MUNICIPIOS_RMB) * anos:
        erros.append(f"esperadas {len(MUNICIPIOS_RMB) * anos} linhas, há {len(df)}")
    if df.duplicated(["cod_ibge", "ano"]).any():
        erros.append("chave cod_ibge + ano duplicada")
    if relatorio["meses_estacao_por_ano"] != [len(MESES_ESTACAO)]:
        erros.append(f"algum ano sem os {len(MESES_ESTACAO)} meses da estação: {relatorio['meses_estacao_por_ano']}")
    if relatorio["chaves_so_num_lado_chirps_sinan"]:
        erros.append("CHIRPS e SINAN não têm as mesmas chaves")
    if vazias := [c for c in DICIONARIO if df[c].isna().any()]:
        erros.append(f"colunas com ausentes: {vazias}")
    if int(df["lepto_casos_ano"].sum()) != relatorio["casos_silver"]:
        erros.append("casos perdidos ou duplicados na soma anual")
    if (df["populacao"] <= 0).any() or (df["lepto_taxa_100mil_ano"] < 0).any():
        erros.append("população não positiva ou taxa negativa")
    if erros:
        raise ValueError("validação da gold de H3 falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    df, relatorio = montar()
    validar(df, relatorio)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"Gold H3 (estação chuvosa): {len(df)} linhas × {df.shape[1]} colunas -> {SAIDA}")
    print(f"  junção: {relatorio}")

    # Anos por faixa em cada município (verificação do nº 38)
    por_mun = df.groupby("cod_ibge")["chuva_estacao_faixa"].value_counts().unstack()[FAIXAS]
    print("  anos por faixa em cada município (mín–máx de 8):")
    for f in FAIXAS:
        print(f"    {f}: {por_mun[f].min()}–{por_mun[f].max()}")

    # Tamanho dos grupos (só contagens; a comparação das taxas é a análise seguinte)
    grupo = df["estacao_acima_normal"].map({True: "acima do normal/extremo", False: "normal/abaixo"})
    tabela = pd.DataFrame({"município × ano": grupo.value_counts(),
                           "com ao menos 1 caso": grupo[df["lepto_casos_ano"] > 0].value_counts()})
    print("  grupos de H3:")
    print("    " + tabela.to_string().replace("\n", "\n    "))
    if tabela.loc["acima do normal/extremo", "com ao menos 1 caso"] < MINIMO_EVENTOS:
        print(f"  aviso: menos de {MINIMO_EVENTOS} município × ano com caso no grupo acima do normal "
              "(pela regra da revisão, H3 ficaria inconclusiva)")


if __name__ == "__main__":
    main()

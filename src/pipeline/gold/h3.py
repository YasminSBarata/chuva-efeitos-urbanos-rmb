"""Gold da H3 inicial (substituída em 2026-12-04, nº 41): meses de chuva extrema por período,
no CHIRPS e no INMET. Continua sendo gerada como registro da versão inicial da hipótese.

H3 inicial: na RMB, os meses de chuva extrema foram mais frequentes em 2017–2024 do que em 2008–2016.

Grão: fonte × unidade × mês. CHIRPS: município × mês (8 × 204 = 1.632 linhas); INMET:
estação × mês (2 × 204 = 408). A faixa é relativa ao mesmo mês do calendário na mesma
unidade (nº 13). No INMET, só meses válidos entram nos percentis e recebem faixa (nº 30).

A gold não testa a diferença entre os períodos (isso é a análise, fora do escopo).

Saída: data/gold/h3_chuva_extrema.parquet.

Uso (na raiz do repositório, depois da silver):
    python -m src.pipeline.gold h3
"""

import pandas as pd

from ..config import ANO_FIM, ANO_INICIO, ESTACOES_INMET, GOLD, H3_ANO_CORTE, INMET_MIN_BASE, MUNICIPIOS_RMB
from .faixas import FAIXAS, TIPO_FAIXA, faixa, limites
from .h1 import ler

TABELA = "h3_chuva_extrema"
SAIDA = GOLD / f"{TABELA}.parquet"
HIPOTESES = ["H3 inicial (substituída)"]
ANALISE_SEGUINTE = (
    "Comparar a proporção de meses 'extremo' entre os dois valores de periodo, por fonte (teste de duas "
    "proporções) e checar tendência na contagem anual de extremos (Mann-Kendall). Limitações: 17 anos; "
    "percentis calculados no mesmo período comparado; A202 com muitos meses inválidos; INMET só em Belém e Castanhal."
)
N_ANOS = ANO_FIM - ANO_INICIO + 1

DICIONARIO = {
    "fonte": ("string", "chirps ou inmet", "gold"),
    "unidade": ("string", "Município (CHIRPS) ou código da estação (INMET)", "config.py"),
    "cod_ibge": ("int32", "Código IBGE do município (7 dígitos)", "config.py"),
    "municipio": ("string", "Nome do município", "config.py"),
    "ano_mes": ("string", "Mês de referência, AAAA-MM", "silver"),
    "ano": ("int16", "Ano de ano_mes", "silver"),
    "mes": ("int8", "Mês do calendário (1–12)", "silver"),
    "periodo": ("string", "Período da H3 (nº 31)", "derivada de H3_ANO_CORTE"),
    "chuva_mm": ("float64", "Chuva do mês (mm)", "CHIRPS ou INMET (silver)"),
    "mes_valido": ("bool", "INMET: ao menos 90% das horas medidas (nº 15); CHIRPS: sempre True", "silver"),
    "chuva_p25": ("float64", "P25 do mesmo mês do calendário na unidade, só meses válidos (mm)", "derivada (nº 13)"),
    "chuva_p75": ("float64", "P75, idem (mm)", "derivada (nº 13)"),
    "chuva_p90": ("float64", "P90, idem (mm)", "derivada (nº 13)"),
    "n_base": ("int16", "Quantidade de valores que sustentam os percentis", "derivada"),
    "chuva_faixa": ("category (ordenada)", "Faixa da chuva (nº 13); vazia em mês inválido", "derivada"),
    "chuva_atipica": ("bool", "Marca de valor atípico (nº 22)", "silver"),
}


def periodo(ano: pd.Series) -> pd.Series:
    antes, depois = f"{ANO_INICIO}-{H3_ANO_CORTE - 1}", f"{H3_ANO_CORTE}-{ANO_FIM}"
    return pd.Series(depois, index=ano.index, dtype="string").mask(ano < H3_ANO_CORTE, antes)


def classificar(df: pd.DataFrame, min_base: int | None = None) -> pd.DataFrame:
    """Limites e faixa por unidade × mês do calendário, ignorando meses inválidos."""
    chuva = df["chuva_mm"].where(df["mes_valido"])
    grupos = [df["unidade"], df["mes"]]
    lim = limites(chuva, grupos)
    saida = pd.concat([df, lim], axis=1)
    saida["n_base"] = chuva.groupby(grupos).transform("count").astype("int16")
    saida["chuva_faixa"] = faixa(chuva, lim)
    if min_base:
        saida.loc[saida["n_base"] < min_base, "chuva_faixa"] = None
    return saida


def montar() -> pd.DataFrame:
    chirps = ler("chirps_mensal").assign(fonte="chirps", mes_valido=True)
    chirps["unidade"] = chirps["municipio"]
    inmet = ler("inmet_mensal").assign(fonte="inmet")
    inmet["unidade"] = inmet["estacao"]
    colunas = ["fonte", "unidade", "cod_ibge", "municipio", "ano_mes", "ano", "mes", "chuva_mm", "mes_valido",
               "chuva_atipica"]
    df = pd.concat([chirps[colunas], inmet[colunas]], ignore_index=True)
    df = classificar(df, INMET_MIN_BASE)
    df["periodo"] = periodo(df["ano"])
    df = df.astype({"fonte": "string", "unidade": "string", "municipio": "string", "ano_mes": "string",
                    "mes_valido": "bool", "chuva_faixa": TIPO_FAIXA})
    return df[list(DICIONARIO)].sort_values(["fonte", "unidade", "ano_mes"]).reset_index(drop=True)


def validar(df: pd.DataFrame) -> None:
    erros = []
    esperadas = (len(MUNICIPIOS_RMB) + len(ESTACOES_INMET)) * N_ANOS * 12
    if len(df) != esperadas:
        erros.append(f"esperadas {esperadas} linhas, há {len(df)}")
    if df.duplicated(["fonte", "unidade", "ano_mes"]).any():
        erros.append("chave fonte + unidade + ano_mes duplicada")
    if df.loc[df["fonte"] == "chirps", "chuva_faixa"].isna().any():
        erros.append("faixa ausente no CHIRPS")
    if df.loc[~df["mes_valido"], "chuva_faixa"].notna().any():
        erros.append("mês inválido com faixa")
    completos = df[df["n_base"] == N_ANOS]
    tem_extremo = completos["chuva_faixa"].eq("extremo").groupby([completos["unidade"], completos["mes"]]).any()
    if not tem_extremo.all():
        erros.append("mês do calendário completo sem nenhum extremo")
    if erros:
        raise ValueError("validação da gold de H3 falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    df = montar()
    validar(df)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"Gold H3: {len(df)} linhas, {df.shape[1]} colunas, em {SAIDA}")
    # só a distribuição no período inteiro; a comparação entre períodos fica em h3_resumo
    contagem = df.groupby(["unidade", "chuva_faixa"], observed=False).size().unstack(fill_value=0)[FAIXAS]
    contagem["min_n_base"] = df.groupby("unidade")["n_base"].min()
    print(contagem.to_string())


if __name__ == "__main__":
    main()

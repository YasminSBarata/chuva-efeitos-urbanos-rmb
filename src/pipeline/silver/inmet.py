"""Silver do INMET: chuva mensal medida nas estações A201 (Belém) e A202 (Castanhal).

Lê os CSVs horários da bronze, converte a hora UTC para o horário de Belém (UTC−3)
antes de atribuir o mês, trata -9999 e vazio como ausentes (nunca como zero) e
marca como válido o mês com pelo menos INMET_FRACAO_MINIMA das horas medidas
(registro de decisões, nº 15 e 18).

Saída: data/silver/inmet_mensal.parquet, uma linha por estação × mês (2 × 204).

Uso (na raiz do repositório, depois da bronze):
    .venv/bin/python -m src.pipeline.silver.inmet
"""

import pandas as pd

from ..bronze import inmet as bronze_inmet
from .qualidade import marcar_atipicos
from ..config import (ANO_FIM, ANO_INICIO, ESTACOES_INMET, INMET_FRACAO_MINIMA, INMET_FUSO_HORAS,
                      MUNICIPIOS_RMB, SILVER)

SAIDA = SILVER / "inmet_mensal.parquet"
AUSENTE = -9999


def hora_para_int(hora: pd.Series) -> pd.Series:
    """'1200 UTC' ou '12:00' → 12."""
    texto = hora.astype("string").str.strip().str.replace(" UTC", "", regex=False).str.replace(":", "", regex=False)
    return pd.to_numeric(texto.str.zfill(4).str[:2], errors="coerce").astype("Int64")


def ler_arquivo(caminho) -> pd.DataFrame:
    """As 3 primeiras colunas (data, hora UTC, precipitação), pela posição: os nomes mudam entre anos."""
    df = pd.read_csv(caminho, sep=";", skiprows=8, encoding="latin-1", usecols=[0, 1, 2],
                     header=0, names=["data", "hora", "precipitacao"], dtype="string")
    df["hora_utc"] = hora_para_int(df.pop("hora"))
    valor = pd.to_numeric(df.pop("precipitacao").str.replace(",", ".", regex=False), errors="coerce")
    df["precipitacao_mm"] = valor.where(valor != AUSENTE)
    return df


def para_horario_local(df: pd.DataFrame) -> pd.DataFrame:
    """Acrescenta o instante local (UTC−3) e o ano_mes local de cada medição."""
    data = pd.to_datetime(df["data"].str.replace("/", "-", regex=False), format="%Y-%m-%d", errors="coerce")
    horas_local = df["hora_utc"].astype("float64") + INMET_FUSO_HORAS  # UTC−3
    saida = df.copy()
    saida["instante_local"] = data + pd.to_timedelta(horas_local, unit="h")
    saida["ano_mes"] = saida["instante_local"].dt.strftime("%Y-%m")
    return saida


def agregar_mensal(df: pd.DataFrame) -> pd.DataFrame:
    """Chuva somada só nas horas com medição; horas válidas, esperadas e mês válido."""
    g = df.groupby(["estacao", "ano_mes"], as_index=False).agg(
        chuva_mm=("precipitacao_mm", lambda s: s.sum(min_count=1)),
        horas_validas=("precipitacao_mm", "count"),
    )
    inicio = pd.to_datetime(g["ano_mes"] + "-01")
    g["horas_esperadas"] = (inicio.dt.days_in_month * 24).astype("int64")
    g["mes_valido"] = g["horas_validas"] >= INMET_FRACAO_MINIMA * g["horas_esperadas"]
    return g


def ler_tudo() -> tuple[pd.DataFrame, list[str]]:
    partes, relatorio = [], []
    for estacao in ESTACOES_INMET:
        for ano in range(ANO_INICIO, ANO_FIM + 1):
            arquivos = sorted((bronze_inmet.PASTA / str(ano)).glob(f"*_{estacao}_*"))
            if len(arquivos) != 1:
                raise FileNotFoundError(f"INMET {estacao} {ano}: esperado 1 CSV, há {len(arquivos)}: rode antes a bronze")
            df = ler_arquivo(arquivos[0])
            df["estacao"] = estacao
            sem_data = int(para_horario_local(df)["instante_local"].isna().sum())
            if sem_data:
                relatorio.append(f"{estacao} {ano}: {sem_data} linhas sem data/hora interpretável")
            partes.append(df)
    return pd.concat(partes, ignore_index=True), relatorio


def validar(df: pd.DataFrame) -> None:
    n_meses = (ANO_FIM - ANO_INICIO + 1) * 12
    erros = []
    if len(df) != len(ESTACOES_INMET) * n_meses:
        erros.append(f"esperadas {len(ESTACOES_INMET) * n_meses} linhas, há {len(df)}")
    if df.duplicated(["estacao", "ano_mes"]).any():
        erros.append("chave estacao + ano_mes duplicada")
    if (df["chuva_mm"] < 0).any():
        erros.append("chuva negativa")
    if not df["ano_mes"].between(f"{ANO_INICIO}-01", f"{ANO_FIM}-12").all():
        erros.append("mês fora do período")
    if (df["horas_validas"] > df["horas_esperadas"]).any():
        erros.append("mais horas válidas que horas no mês (medição duplicada?)")
    if erros:
        raise ValueError("validação da silver do INMET falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    horario, relatorio = ler_tudo()
    local = para_horario_local(horario)
    local = local[local["ano_mes"].between(f"{ANO_INICIO}-01", f"{ANO_FIM}-12")]
    if local.duplicated(["estacao", "instante_local"]).any():
        raise ValueError("medição horária duplicada na mesma estação")

    grade = pd.MultiIndex.from_product(
        [list(ESTACOES_INMET), pd.period_range(f"{ANO_INICIO}-01", f"{ANO_FIM}-12", freq="M").strftime("%Y-%m")],
        names=["estacao", "ano_mes"])
    df = agregar_mensal(local).set_index(["estacao", "ano_mes"]).reindex(grade).reset_index()
    inicio = pd.to_datetime(df["ano_mes"] + "-01")
    df["horas_esperadas"] = (inicio.dt.days_in_month * 24).astype("int64")
    df["horas_validas"] = df["horas_validas"].fillna(0).astype("int64")
    df["mes_valido"] = df["horas_validas"] >= INMET_FRACAO_MINIMA * df["horas_esperadas"]

    df["cod_ibge"] = df["estacao"].map(ESTACOES_INMET)
    df["municipio"] = df["cod_ibge"].map(MUNICIPIOS_RMB)
    df["ano"], df["mes"] = inicio.dt.year, inicio.dt.month
    # nº 22: só meses válidos entram na comparação; meses inválidos ficam sem marca
    df["chuva_atipica"] = marcar_atipicos(df["chuva_mm"].where(df["mes_valido"]), [df["estacao"], df["mes"]])
    df = df.astype({"estacao": "string", "cod_ibge": "int32", "municipio": "string", "ano_mes": "string",
                    "ano": "int16", "mes": "int8", "chuva_mm": "float64", "horas_validas": "int16",
                    "horas_esperadas": "int16", "mes_valido": "bool", "chuva_atipica": "bool"})
    df = df[["estacao", "cod_ibge", "municipio", "ano_mes", "ano", "mes",
             "chuva_mm", "horas_validas", "horas_esperadas", "mes_valido", "chuva_atipica"]]
    df = df.sort_values(["estacao", "ano_mes"]).reset_index(drop=True)

    validar(df)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"INMET silver: {len(df)} linhas × {df.shape[1]} colunas -> {SAIDA}")
    for linha in relatorio:
        print(f"  aviso: {linha}")
    invalidos = df.groupby("estacao")["mes_valido"].agg(lambda s: int((~s).sum())).to_dict()
    print(f"  meses inválidos (< {INMET_FRACAO_MINIMA:.0%} das horas) por estação: {invalidos}")
    print(f"  meses válidos com chuva atípica por estação: {df.groupby('estacao')['chuva_atipica'].sum().to_dict()}")


if __name__ == "__main__":
    main()

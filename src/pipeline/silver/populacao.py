"""Silver da população: população anual por município da RMB, 2008–2024.

Junta as três respostas do SIDRA guardadas na bronze (estimativas, Censo 2010,
Censo 2022) e interpola os anos que nenhuma fonte cobre (só 2023), conforme a
decisão da equipe (registro de decisões, nº 14).

Saída: data/silver/populacao_anual.parquet, uma linha por município × ano.

Uso (na raiz do repositório, depois da bronze):
    .venv/bin/python -m src.pipeline.silver.populacao
"""

import json

import pandas as pd

from ..bronze import populacao as bronze_populacao
from ..config import ANO_FIM, ANO_INICIO, MUNICIPIOS_RMB, POPULACAO_CONSULTAS, SILVER

SAIDA = SILVER / "populacao_anual.parquet"
ORIGEM = {"estimativas": "estimativa", "censo2010": "censo", "censo2022": "censo"}


def ler_consulta(nome: str, consulta: dict) -> pd.DataFrame:
    caminho = bronze_populacao.PASTA / f"sidra_{consulta['tabela']}_{nome}.json"
    if not caminho.exists():
        raise FileNotFoundError(f"{caminho} não existe: rode antes a bronze da população")
    with open(caminho, encoding="utf-8") as f:
        linhas = json.load(f)[1:]  # a primeira linha da API é o cabeçalho
    df = pd.DataFrame({
        "cod_ibge": [int(r["D1C"]) for r in linhas],
        "ano": [int(r["D3C"]) for r in linhas],
        "valor": [r["V"] for r in linhas],
    })
    if not df["valor"].str.fullmatch(r"\d+").all():
        raise ValueError(f"{caminho.name}: valor não inteiro na resposta da API")
    df["populacao"] = df.pop("valor").astype("int64")
    df["origem_populacao"] = ORIGEM[nome]
    return df


def interpolar_faltantes(df: pd.DataFrame, anos=range(ANO_INICIO, ANO_FIM + 1)) -> pd.DataFrame:
    """Completa os anos sem valor por interpolação linear entre os anos vizinhos do mesmo município."""
    grade = pd.MultiIndex.from_product([sorted(df["cod_ibge"].unique()), list(anos)], names=["cod_ibge", "ano"])
    serie = df.set_index(["cod_ibge", "ano"]).reindex(grade).reset_index()
    faltando = serie["populacao"].isna()
    serie["populacao"] = (
        serie.groupby("cod_ibge")["populacao"]
        .transform(lambda s: s.astype("float64").interpolate(method="linear", limit_area="inside"))
        .round()
    )
    serie.loc[faltando, "origem_populacao"] = "interpolacao"
    return serie


def validar(df: pd.DataFrame) -> None:
    erros = []
    esperado = len(MUNICIPIOS_RMB) * (ANO_FIM - ANO_INICIO + 1)
    if len(df) != esperado:
        erros.append(f"esperadas {esperado} linhas, há {len(df)}")
    if set(df["cod_ibge"]) != set(MUNICIPIOS_RMB):
        erros.append("conjunto de municípios diferente do recorte")
    if df.duplicated(["cod_ibge", "ano"]).any():
        erros.append("chave cod_ibge + ano duplicada")
    if df["populacao"].isna().any() or (df["populacao"] <= 0).any():
        erros.append("população ausente ou não positiva")
    if erros:
        raise ValueError("validação da silver da população falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    partes = [ler_consulta(nome, c) for nome, c in POPULACAO_CONSULTAS.items()]
    df = pd.concat(partes, ignore_index=True)
    df = df[df["ano"].between(ANO_INICIO, ANO_FIM) & df["cod_ibge"].isin(MUNICIPIOS_RMB)]
    if df.duplicated(["cod_ibge", "ano"]).any():
        raise ValueError("mais de uma fonte para o mesmo município × ano")

    df = interpolar_faltantes(df)
    df["municipio"] = df["cod_ibge"].map(MUNICIPIOS_RMB)
    df = df.astype({"cod_ibge": "int32", "ano": "int16", "populacao": "int64",
                    "origem_populacao": "string", "municipio": "string"})
    df = df[["cod_ibge", "municipio", "ano", "populacao", "origem_populacao"]]
    df = df.sort_values(["cod_ibge", "ano"]).reset_index(drop=True)

    validar(df)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(SAIDA, index=False)
    print(f"População silver: {len(df)} linhas × {df.shape[1]} colunas -> {SAIDA}")
    print(f"  origem: {df['origem_populacao'].value_counts().to_dict()}")
    print(f"  anos interpolados: {sorted(df.loc[df['origem_populacao'] == 'interpolacao', 'ano'].unique().tolist())}")


if __name__ == "__main__":
    main()

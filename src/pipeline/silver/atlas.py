"""Silver do Atlas Digital de Desastres: eventos hidrológicos nos 8 municípios da RMB.

Filtros (registro de decisões, nº 21): Cod_IBGE_Mun da RMB → COBRADE hidrológico
(COBRADE_HIDRO: inundação, enxurrada, alagamento), qualquer Status → data do evento
em 2008–2024. Fica no grão de evento (um protocolo por linha); somar por município × mês
é tarefa da gold.

Saída: data/silver/atlas_eventos.parquet.

Uso (na raiz do repositório, depois da bronze):
    .venv/bin/python -m src.pipeline.silver.atlas
"""

import pandas as pd

from ..bronze import atlas as bronze_atlas
from ..config import ANO_FIM, ANO_INICIO, COBRADE_HIDRO, MUNICIPIOS_RMB, SILVER

SAIDA = SILVER / "atlas_eventos.parquet"
DANOS = {"DH_MORTOS": "mortos", "DH_FERIDOS": "feridos", "DH_ENFERMOS": "enfermos",
         "DH_DESABRIGADOS": "desabrigados", "DH_DESALOJADOS": "desalojados"}
COLUNAS = ["Protocolo_S2iD", "Cod_IBGE_Mun", "Data_Evento", "Data_Registro", "Cod_Cobrade", "Status", *DANOS]


def arquivo_bronze():
    arquivos = sorted(bronze_atlas.PASTA.glob("*.csv"))
    if len(arquivos) != 1:
        raise FileNotFoundError(f"esperado 1 CSV em {bronze_atlas.PASTA}, há {len(arquivos)}: rode antes a bronze do Atlas")
    return arquivos[0]


def validar(df: pd.DataFrame) -> None:
    erros = []
    if df["protocolo"].duplicated().any():
        erros.append("protocolo duplicado")
    if not df["cod_ibge"].isin(MUNICIPIOS_RMB).all():
        erros.append("município fora da RMB")
    if not df["tipo"].isin(COBRADE_HIDRO.values()).all():
        erros.append("tipo fora do grupo hidrológico")
    if df["data_evento"].isna().any() or not df["data_evento"].dt.year.between(ANO_INICIO, ANO_FIM).all():
        erros.append("data do evento ausente ou fora do período")
    for c in DANOS.values():
        if (df[c] < 0).any():
            erros.append(f"{c} negativo")
    if erros:
        raise ValueError("validação da silver do Atlas falhou:\n- " + "\n- ".join(erros))


def main() -> None:
    bruto = pd.read_csv(arquivo_bronze(), sep=";", encoding="latin-1", dtype="string", usecols=COLUNAS)
    relatorio = {"registros_lidos": len(bruto)}
    df = bruto[pd.to_numeric(bruto["Cod_IBGE_Mun"], errors="coerce").isin(MUNICIPIOS_RMB)]
    relatorio["registros_rmb_todos_tipos"] = len(df)
    df = df[df["Cod_Cobrade"].str.strip().isin(COBRADE_HIDRO)]
    relatorio["registros_rmb_hidrologicos"] = len(df)

    evento = pd.to_datetime(df["Data_Evento"], format="%d/%m/%Y", errors="coerce")
    registro = pd.to_datetime(df["Data_Registro"], format="%d/%m/%Y", errors="coerce")
    saida = pd.DataFrame({
        "protocolo": df["Protocolo_S2iD"].str.strip(),
        "cod_ibge": df["Cod_IBGE_Mun"].astype(int),
        "cobrade": df["Cod_Cobrade"].str.strip(),
        "tipo": df["Cod_Cobrade"].str.strip().map(COBRADE_HIDRO),
        "status": df["Status"].str.strip(),
        "data_evento": evento.fillna(registro),
        "origem_data": evento.notna().map({True: "evento", False: "registro"}),
    })
    for original, novo in DANOS.items():
        saida[novo] = pd.to_numeric(df[original].str.replace(",", ".", regex=False), errors="coerce")
    relatorio["sem_data"] = int(saida["data_evento"].isna().sum())
    saida = saida.dropna(subset=["data_evento"])
    no_periodo = saida["data_evento"].dt.year.between(ANO_INICIO, ANO_FIM)
    relatorio["fora_do_periodo"] = int((~no_periodo).sum())
    saida = saida[no_periodo].copy()

    saida["municipio"] = saida["cod_ibge"].map(MUNICIPIOS_RMB)
    saida["ano_mes"] = saida["data_evento"].dt.strftime("%Y-%m")
    saida["pre_2013"] = saida["data_evento"].dt.year < 2013
    saida = saida.astype({"protocolo": "string", "cod_ibge": "int32", "municipio": "string", "cobrade": "string",
                          "tipo": "string", "status": "string", "origem_data": "string", "ano_mes": "string",
                          **{c: "Int64" for c in DANOS.values()}})
    saida = saida[["protocolo", "cod_ibge", "municipio", "data_evento", "ano_mes", "origem_data", "cobrade", "tipo",
                   "status", *DANOS.values(), "pre_2013"]]
    saida = saida.sort_values(["cod_ibge", "data_evento", "protocolo"]).reset_index(drop=True)

    validar(saida)
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    saida.to_parquet(SAIDA, index=False)
    print(f"Atlas silver: {len(saida)} eventos × {saida.shape[1]} colunas -> {SAIDA}")
    for k, v in relatorio.items():
        print(f"  {k}: {v}")
    print(f"  por tipo: {saida['tipo'].value_counts().to_dict()}")
    print(f"  por município: {saida['municipio'].value_counts().to_dict()}")
    print(f"  por status: {saida['status'].value_counts().to_dict()}")
    print(f"  pré-2013: {int(saida['pre_2013'].sum())}; data de registro usada: {int((saida['origem_data'] == 'registro').sum())}")
    print(f"  danos vazios (desabrigados ou desalojados): {int(saida[['desabrigados', 'desalojados']].isna().any(axis=1).sum())}")


if __name__ == "__main__":
    main()

"""Exporta a camada gold para o painel (painel/dados.js).

O painel é uma página HTML estática (painel/index.html). Ela lê os dados de um
arquivo .js, e não de um JSON, para abrir direto do disco, com dois cliques,
sem servidor: navegadores bloqueiam fetch() em páginas abertas como file://.

O painel só mostra o que está na gold. Nenhum teste estatístico é feito aqui;
a única conta nova é a mediana da taxa no mesmo mês do calendário, usada como
linha de referência nas fichas da H2.

Uso (na raiz do repositório, depois da gold):
    python -m src.pipeline.painel
"""

import json
from pathlib import Path

import pandas as pd

from .config import GOLD

RAIZ = Path(__file__).resolve().parents[2]
SAIDA = RAIZ / "painel" / "dados.js"

FAIXAS = ["abaixo do normal", "normal", "acima do normal", "extremo"]
ESTACOES = {"A201": 1501402, "A202": 1502400}  # Belém e Castanhal


def ler(nome: str) -> pd.DataFrame:
    caminho = GOLD / f"{nome}.parquet"
    if not caminho.exists():
        raise SystemExit(f"Falta {caminho}. Rode antes: python -m src.pipeline.gold")
    return pd.read_parquet(caminho)


def num(valor, casas: int = 3):
    """None para ausente; número arredondado para o resto (JSON menor)."""
    if pd.isna(valor):
        return None
    return round(float(valor), casas)


def faixa_idx(valor):
    return None if pd.isna(valor) else FAIXAS.index(str(valor))


def montar() -> dict:
    h1 = ler("h1_alagamento_leptospirose").sort_values(["cod_ibge", "ano_mes"])
    h2 = ler("h2_impacto_hidrologico").sort_values(["cod_ibge", "ano_mes"])
    h3 = ler("h3_chuva_extrema")
    h3_resumo = ler("h3_resumo")

    meses = sorted(h1["ano_mes"].unique())
    assert len(meses) == 204, f"esperava 204 meses, veio {len(meses)}"

    base = h1.merge(
        h2[["cod_ibge", "ano_mes", "internacoes_diarreia", "taxa_diarreia_sih_100k",
            "desabrigados_atlas", "desalojados_atlas", "meses_com_desastre_3m"]],
        on=["cod_ibge", "ano_mes"], how="left", validate="one_to_one")
    assert len(base) == len(h1)

    # Referência das fichas da H2: mediana da taxa no mesmo mês do calendário, por município.
    for col in ("lepto_taxa_100mil", "taxa_diarreia_sih_100k"):
        base[f"{col}_mediana_mes"] = base.groupby(["cod_ibge", "mes"])[col].transform("median")

    municipios = []
    for (cod, nome), d in base.groupby(["cod_ibge", "municipio"], sort=False):
        d = d.set_index("ano_mes").reindex(meses)
        municipios.append({
            "cod": int(cod),
            "nome": str(nome),
            "populacao_2024": int(d["populacao"].iloc[-1]),
            "chuva": [num(v, 1) for v in d["chuva_mm"]],
            "faixa": [faixa_idx(v) for v in d["chuva_faixa"]],
            "p90": [num(v, 1) for v in d["chuva_p90"]],
            "desastres": [int(v) for v in d["n_desastres_hidro"]],
            "desalojados": [int(v) for v in d["desalojados_atlas"]],
            "desabrigados": [int(v) for v in d["desabrigados_atlas"]],
            "desastres_3m": [int(v) for v in d["meses_com_desastre_3m"]],
            "lepto_casos": [int(v) for v in d["casos_leptospirose"]],
            "lepto_taxa": [num(v) for v in d["lepto_taxa_100mil"]],
            "lepto_mediana_mes": [num(v) for v in d["lepto_taxa_100mil_mediana_mes"]],
            "gastro_casos": [int(v) for v in d["internacoes_diarreia"]],
            "gastro_taxa": [num(v, 2) for v in d["taxa_diarreia_sih_100k"]],
            "gastro_mediana_mes": [num(v, 2) for v in d["taxa_diarreia_sih_100k_mediana_mes"]],
        })
    municipios.sort(key=lambda m: -m["populacao_2024"])

    estacoes = []
    inmet = h3[h3["fonte"] == "inmet"]
    for codigo, cod_ibge in ESTACOES.items():
        d = inmet[inmet["unidade"] == codigo].set_index("ano_mes").reindex(meses)
        estacoes.append({
            "codigo": codigo,
            "cod_ibge": cod_ibge,
            "chuva": [num(v, 1) for v in d["chuva_mm"]],
            "valido": [bool(v) for v in d["mes_valido"]],
            "faixa": [faixa_idx(v) for v in d["chuva_faixa"]],
        })

    resumo = [{
        "fonte": r.fonte, "unidade": r.unidade, "periodo": r.periodo,
        "avaliados": int(r.meses_avaliados), "extremos": int(r.meses_extremo),
        "proporcao": num(r.prop_extremo, 4), "invalidos": int(r.meses_invalidos),
    } for r in h3_resumo.itertuples()]

    return {
        "meses": meses,
        "faixas": FAIXAS,
        "municipios": municipios,
        "estacoes": estacoes,
        "h3_resumo": resumo,
    }


def main() -> None:
    dados = montar()
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    texto = json.dumps(dados, ensure_ascii=False, separators=(",", ":"))
    SAIDA.write_text(
        "// Gerado por: python -m src.pipeline.painel (não editar à mão)\n"
        f"window.DADOS = {texto};\n", encoding="utf-8")
    n_eventos = sum(sum(1 for v in m["desastres"] if v) for m in dados["municipios"])
    print(f"Painel: {len(dados['municipios'])} municípios × {len(dados['meses'])} meses, "
          f"{n_eventos} meses com desastre → {SAIDA} ({SAIDA.stat().st_size / 1024:.0f} KB)")


if __name__ == "__main__":
    main()

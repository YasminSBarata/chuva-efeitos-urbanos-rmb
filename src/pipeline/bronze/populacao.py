"""Bronze da população municipal: API do SIDRA/IBGE (estimativas e Censos 2010 e 2022).

Cada consulta vira um arquivo JSON com a resposta da API exatamente como veio.
Uso (na raiz do repositório):
    python -m src.pipeline.bronze.populacao
"""

import json

from .. import manifest
from ..config import ANO_FIM, ANO_INICIO, BRONZE, MUNICIPIOS_RMB, POPULACAO_CONSULTAS, SIDRA_URL

DATASET = "populacao"
PASTA = BRONZE / "populacao"


def url(consulta: dict) -> str:
    return SIDRA_URL.format(
        tabela=consulta["tabela"], variavel=consulta["variavel"],
        municipios=",".join(str(c) for c in MUNICIPIOS_RMB),
        anos=",".join(str(a) for a in consulta["anos"]),
    )


def ler(caminho) -> list[dict]:
    with open(caminho, encoding="utf-8") as f:
        return json.load(f)


def volume(caminho) -> tuple[int, int]:
    """Linhas de dados (sem a linha de cabeçalho da API) e colunas."""
    dados = ler(caminho)
    return len(dados) - 1, len(dados[0])


def conferir(caminho, consulta: dict) -> list[str]:
    """Pares município × ano pedidos que não vieram (ou vieram sem valor numérico)."""
    vindos = {(r["D1C"], r["D3C"]) for r in ler(caminho)[1:] if r["V"].isdigit()}
    return [f"{m}/{a}" for m in MUNICIPIOS_RMB for a in consulta["anos"] if (str(m), str(a)) not in vindos]


def main(force: bool = False) -> manifest.Relatorio:
    relatorio = manifest.Relatorio()
    for nome, consulta in POPULACAO_CONSULTAS.items():
        destino = PASTA / f"sidra_{consulta['tabela']}_{nome}.json"
        endereco = url(consulta)
        manifest.coletar_arquivo(
            relatorio, DATASET, destino, endereco, "JSON",
            lambda d, u=endereco: manifest.baixar(u, d), volume, force,
        )
        if destino.exists() and (faltando := conferir(destino, consulta)):
            relatorio.erros.append(f"{DATASET}: {destino.name}: sem valor para {', '.join(faltando)}")
    cobertos = {a for c in POPULACAO_CONSULTAS.values() for a in c["anos"]}
    sem_fonte = [a for a in range(ANO_INICIO, ANO_FIM + 1) if a not in cobertos]
    if sem_fonte:
        relatorio.avisos.append(f"{DATASET}: anos sem nenhuma fonte (tratar na silver): {sem_fonte}")
    return relatorio


if __name__ == "__main__":
    from .__main__ import executar

    raise SystemExit(executar([DATASET]))

## Why

A bronze está completa (7 fontes, reexecutável) e a pergunta de pesquisa e as três hipóteses estão escritas, mas só o CHIRPS tem silver. Sem a silver das outras fontes, nenhuma tabela gold pode ser montada. O enunciado pede para a silver "dados limpos, tipados e padronizados, com chaves harmonizadas entre os datasets e validações de qualidade"; este change faz isso para INMET, SINAN, SIH, Atlas e população. A gold fica para um change seguinte.

## What Changes

- **Silver** das fontes que ainda não têm: INMET (chuva mensal medida em Belém e Castanhal), SINAN (casos confirmados de leptospirose), SIH (internações por diarreia A00–A09 e leptospirose A27), Atlas (desastres hidrológicos) e população anual. Todas com código IBGE de 7 dígitos, `ano_mes` (ou `ano`, na população), snake_case em português, Parquet e validações de qualidade que param o pipeline se falharem.
- Comando único `python -m src.pipeline.silver` (inclui o CHIRPS que já existe) e a seção "Como reexecutar → Silver" do README.
- Cada decisão sobre os dados vira uma linha no registro de decisões, com a hipótese operacional escrita antes e o resultado depois.

Decisões da equipe já tomadas (2026-12-03) que este change usa:
- população: estimativas do IBGE como publicadas, Censos em 2010 e 2022, 2023 interpolado entre 2022 e 2024;
- mês do INMET válido com ≥ 90% das horas medidas.

Fora do escopo: a gold (vem num change seguinte), testes estatísticos, a apresentação, a justificativa do tema e a bibliografia.

## Capabilities

### New Capabilities
- `silver-inmet`: chuva mensal medida nas estações A201 e A202, com horário convertido para UTC−3, ausentes tratados e indicador de mês válido.
- `silver-sinan`: casos confirmados de leptospirose por município de residência e mês dos primeiros sintomas.
- `silver-sih`: internações por diarreia (A00–A09) e leptospirose (A27) por município de residência e mês de internação.
- `silver-atlas`: eventos de desastre hidrológico (alagamento, inundação, enxurrada) nos 7 municípios, com danos humanos.
- `silver-populacao`: população anual por município, 2008–2024, com a origem de cada valor.

### Modified Capabilities
(nenhuma: ainda não há specs arquivadas em `openspec/specs/`)

## Impact

- Código novo em `src/pipeline/silver/` (5 módulos + `__main__.py`); constantes novas em `src/pipeline/config.py` (COBRADE, limiar do INMET, critério de contagem do SIH).
- Saídas em `data/silver/*.parquet` (não versionadas).
- `docs/registro_decisoes.md` ganha uma linha por decisão de limpeza, filtro e agregação, e as linhas das decisões da equipe de 2026-12-03 usadas na silver.
- README: "Como reexecutar → Silver" e status.
- Dependências: as do `requirements.txt` bastam (`pyreaddbc` vem com o `pysus`).

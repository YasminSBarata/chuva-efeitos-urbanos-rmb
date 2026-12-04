## Why

A H3 ("na RMB, os meses de chuva extrema foram mais frequentes entre 2017 e 2024 do que entre 2008 e 2016") é a primeira hipótese com todas as entradas prontas na silver (`chirps_mensal`, `inmet_mensal`). O enunciado exige uma gold com "tabelas analíticas que integram os dois datasets, com dicionário de dados, e a indicação de qual tabela atende a cada hipótese", e que "deixe claro qual análise viria em seguida para cada hipótese, sem executá-la". Hoje `src/pipeline/gold/` está vazio.

## What Changes

- **Faixas de chuva** (registro de decisões nº 13, decidido): para cada município × mês do CHIRPS e para cada estação × mês válido do INMET, comparar a chuva com os percentis P25, P75 e P90 do **mesmo mês do calendário** na mesma unidade, de 2008 a 2024, e classificar em abaixo do normal / normal / acima do normal / extremo. A tabela do CHIRPS também serve à H1 e à H2.
- **Período da H3:** coluna `periodo` (2008–2016 / 2017–2024), com o ano de corte numa constante de `config.py`. 🗳️ O corte ainda é pendência da equipe.
- **Tabela-resumo da H3:** por fonte, unidade (município, estação e RMB) e período: meses avaliados, meses "extremo" e proporção de meses "extremo". Mostra também quantos meses do INMET ficaram fora por falha (A201: 14; A202: 77 de 204).
- **Dicionário de dados** das tabelas novas e **mapa H3 → tabela**, com a análise que viria depois (sem executá-la).
- **Comando** `python -m src.pipeline.gold [h3]`, reexecutável, com saídas Parquet em `data/gold/`.
- Linhas no `docs/registro_decisoes.md` para cada decisão da gold (método do percentil, empates, meses INMET inválidos, corte), com a hipótese operacional escrita antes.

## Capabilities

### New Capabilities
- `gold-chuva-faixas`: faixas de chuva relativas ao mesmo mês do calendário, para o CHIRPS (8 municípios) e para o INMET (2 estações, só meses válidos).
- `gold-h3`: tabela-resumo da H3 (proporção de meses extremos por período), dicionário e mapa hipótese → tabela.

### Modified Capabilities
_(nenhuma: as specs de silver não mudam)_

## Impact

- **Código novo:** `src/pipeline/gold/{__main__,faixas,h3}.py`; teste sem rede em `tests/test_gold_faixas.py`.
- **Código alterado:** `src/pipeline/config.py` (constante `H3_ANO_CORTE`, percentis das faixas).
- **Dados:** `data/gold/chuva_faixas.parquet` (1.632 linhas), `data/gold/inmet_faixas.parquet` (408), `data/gold/h3_resumo.parquet` (dezenas de linhas). Não versionados.
- **Documentação:** dicionário e mapa hipótese → tabela (arquivo em `docs/` que o notebook da gold vai reaproveitar), registro de decisões, README (status).
- **Dependências:** nenhuma nova (pandas, pyarrow).

## Conformidade com o enunciado

- **De acordo:**
  - Gold "integra os dois datasets": CHIRPS e INMET, lado a lado no resumo da H3.
  - "Dicionário de dados" e "indicação de qual tabela atende a cada hipótese": no dicionário e no mapa.
  - "Qual análise viria em seguida, sem executá-la": o mapa aponta a análise e nenhum teste é rodado.
  - "Qual o grão de cada tabela": declarado no dicionário.
- **Diverge ou falta (decisão da equipe, não decidida aqui):**
  - **Corte 2016/2017:** sem justificativa registrada. O enunciado avalia "a forma como cada escolha foi justificada".
  - **Falhas do INMET:** A202 tem 38% dos meses inválidos. A regra de 90% (nº 15) está decidida, mas a equipe precisa dizer se a A202 continua na H3 e como declarar a limitação.
  - **Versão revisada da H3:** proposta, não aprovada. Este change segue as variáveis da versão revisada (proporção, só meses válidos). Se a equipe ficar com a versão inicial ("número de meses"), basta trocar a coluna lida no resumo.
  - **Fora deste change:** o notebook da gold (entregável 3) e a apresentação. O formato da apresentação não foi decidido.

# silver-populacao Specification

## Purpose
Montar a população anual de cada município da RMB de 2008 a 2024, denominador das taxas por 100 mil habitantes.

## Requirements

### Requirement: Série anual completa com origem
A silver SHALL produzir uma linha por município × ano de 2008 a 2024 (8 × 17 = 136), usando as estimativas do IBGE como publicadas, o Censo em 2010 e 2022, e a interpolação linear entre 2022 e 2024 para 2023; cada linha SHALL dizer a origem do valor (estimativa, censo ou interpolação).

#### Scenario: Ano sem publicação
- **WHEN** a silver monta o ano de 2023
- **THEN** a população é a média de 2022 e 2024 (interpolação linear de um ano) e a origem é `interpolacao`

#### Scenario: Ano de Censo
- **WHEN** a silver monta 2010
- **THEN** o valor é o do Censo 2010 e a origem é `censo`

### Requirement: Validações
O pipeline SHALL parar com erro se faltar algum município × ano, se algum valor não for inteiro positivo, ou se o valor de uma resposta da API não corresponder ao município e ano pedidos.

#### Scenario: Série completa
- **WHEN** a silver da população termina sem erro
- **THEN** `data/silver/populacao_anual.parquet` tem 136 linhas, todas com população > 0

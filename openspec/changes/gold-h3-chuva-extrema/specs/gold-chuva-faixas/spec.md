## Purpose

Classificar cada mês de chuva, por município (CHIRPS) e por estação (INMET), em faixas relativas ao mesmo mês do calendário, para separar "mês extremo" de "estação chuvosa" em todas as hipóteses.

## ADDED Requirements

### Requirement: Faixas pelo mesmo mês do calendário
Cada linha SHALL receber `chuva_faixa` comparando `chuva_mm` com P25, P75 e P90 dos valores do mesmo mês do calendário na mesma unidade (município ou estação), de `ANO_INICIO` a `ANO_FIM`: `abaixo do normal` (< P25), `normal` (P25 a P75), `acima do normal` (> P75 até P90) e `extremo` (> P90). Os percentis SHALL vir de `config.py` e os limites usados SHALL ficar como colunas na tabela.

#### Scenario: Classificação de um mês
- **WHEN** a chuva de Belém em março de 2010 é maior que o P90 dos 17 marços de Belém
- **THEN** a linha tem `chuva_faixa = "extremo"` e as colunas `chuva_p25`, `chuva_p75` e `chuva_p90` mostram os limites usados

#### Scenario: Valor igual ao limite
- **WHEN** a chuva de um mês é exatamente igual ao P90
- **THEN** a linha fica em `acima do normal`, porque "extremo" exige valor maior que o P90

### Requirement: Tabela do CHIRPS
As linhas `fonte = chirps` de `data/gold/h3_chuva_extrema.parquet` SHALL ser uma por município × mês, com todos os municípios de `MUNICIPIOS_RMB` e todos os meses do período, sem chave duplicada e sem faixa ausente.

#### Scenario: Grade completa
- **WHEN** a gold roda com 8 municípios e 2008–2024
- **THEN** a tabela tem 1.632 linhas, chave `cod_ibge` + `ano_mes` única e nenhuma `chuva_faixa` nula

### Requirement: Tabela do INMET só com meses válidos
As linhas `fonte = inmet` de `h3_chuva_extrema` SHALL ser uma por estação × mês. Os percentis SHALL ser calculados só com meses `mes_valido = True`, e um mês inválido SHALL ter `chuva_faixa` nula, sem ser descartado da tabela.

#### Scenario: Mês com falha da estação
- **WHEN** um mês da A202 tem menos de 90% das horas medidas
- **THEN** a linha continua na tabela com `mes_valido = False` e `chuva_faixa` nula, e não entra no cálculo dos percentis

### Requirement: Validação da distribuição
A gold SHALL relatar, por unidade, quantos meses caíram em cada faixa, e SHALL parar com erro se alguma unidade com todos os 17 valores de um mês do calendário não tiver nenhum mês "extremo" nesse mês do calendário.

#### Scenario: Conferência do P90
- **WHEN** a gold termina de classificar o CHIRPS
- **THEN** o relatório mostra cerca de 10% dos meses como "extremo" em cada município, como previsto no registro de decisões nº 13

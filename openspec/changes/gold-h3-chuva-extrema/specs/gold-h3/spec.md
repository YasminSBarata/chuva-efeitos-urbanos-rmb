## Purpose

Entregar a tabela que atende à H3 (frequência de meses de chuva extrema em 2008–2016 × 2017–2024, no CHIRPS e no INMET), com dicionário de dados e a indicação da análise seguinte, sem executá-la.

## ADDED Requirements

### Requirement: Período da H3
As tabelas de faixas SHALL ter a coluna `periodo`, com os valores `2008-2016` e `2017-2024` derivados do ano de corte definido em `config.py` (`H3_ANO_CORTE`).

#### Scenario: Mudança do corte
- **WHEN** a equipe muda `H3_ANO_CORTE` em `config.py`
- **THEN** os rótulos de `periodo` e o resumo da H3 mudam na próxima execução, sem alteração no código

### Requirement: Resumo da H3
`data/gold/h3_resumo.parquet` SHALL ter uma linha por fonte (`chirps`, `inmet`) × unidade (cada município, cada estação e o total `RMB` do CHIRPS) × período, com `meses_avaliados`, `meses_extremo` e `prop_extremo` (= `meses_extremo / meses_avaliados`). No INMET, `meses_avaliados` SHALL contar só meses válidos, e a tabela SHALL ter `meses_invalidos`.

#### Scenario: Estação com falhas
- **WHEN** o resumo é gerado para a A202
- **THEN** cada período mostra os meses válidos avaliados e os inválidos, e a soma dos dois dá os meses do período

#### Scenario: Total da RMB
- **WHEN** o resumo é gerado para o CHIRPS
- **THEN** há uma linha `RMB` por período, que soma os meses avaliados e os meses extremos dos 8 municípios

### Requirement: Sem teste estatístico
A gold da H3 SHALL NOT calcular testes estatísticos, valores-p ou modelos. Só contagens e proporções.

#### Scenario: Conteúdo do resumo
- **WHEN** alguém abre `h3_resumo.parquet`
- **THEN** encontra só contagens e proporções, sem estatística de teste

### Requirement: Dicionário e mapa hipótese → tabela
Cada coluna das tabelas `chuva_faixas`, `inmet_faixas` e `h3_resumo` SHALL estar documentada com nome, tipo, unidade, descrição e origem. Um mapa SHALL ligar a H3 às tabelas e colunas que a atendem, e SHALL dizer qual análise viria em seguida e quais limitações a acompanham.

#### Scenario: Mapa da H3
- **WHEN** alguém procura o que atende à H3
- **THEN** o mapa aponta `h3_resumo` (`prop_extremo` por `fonte`, `unidade` e `periodo`) e as tabelas de faixas, descreve a análise seguinte e cita as limitações: 17 anos, A202 com 38% dos meses inválidos e INMET só em Belém e Castanhal

### Requirement: Comando reexecutável
A gold da H3 SHALL rodar da raiz com `python -m src.pipeline.gold` (todas as partes) ou `python -m src.pipeline.gold h3`, ler só a silver e chegar às mesmas tabelas em execuções repetidas.

#### Scenario: Segunda execução
- **WHEN** a gold roda duas vezes sem mudança na silver
- **THEN** os Parquet gerados têm o mesmo conteúdo

#### Scenario: Silver ausente
- **WHEN** `chirps_mensal.parquet` ou `inmet_mensal.parquet` não existe
- **THEN** o comando diz qual arquivo falta, indica rodar a silver e termina com código diferente de zero

# silver-inmet Specification

## Purpose
Transformar os CSVs horários das estações A201 (Belém) e A202 (Castanhal) da bronze em chuva mensal medida, para validar o CHIRPS e para H3.

## Requirements

### Requirement: Chuva mensal em horário local
A silver SHALL somar a precipitação horária por mês no horário de Belém (UTC−3), convertendo a hora UTC dos arquivos antes de atribuir cada medição a um mês, e SHALL ler os dois formatos de cabeçalho e de data/hora que existem entre os anos.

#### Scenario: Hora que muda de mês
- **WHEN** uma medição está em `2015-04-01 01:00 UTC`
- **THEN** ela conta em `2015-03` (31/03 às 22:00 em Belém)

#### Scenario: Formatos diferentes entre anos
- **WHEN** a silver lê o arquivo de 2008 (`DATA (YYYY-MM-DD)`, `HORA (UTC)`) e o de 2024 (`Data`, `Hora UTC`)
- **THEN** as duas leituras produzem o mesmo esquema de saída, sem linhas descartadas por formato

### Requirement: Ausentes e mês válido
Valores `-9999` ou vazios SHALL ser tratados como ausentes e nunca somados como zero. Cada mês SHALL trazer as horas com medição, as horas esperadas e um indicador de mês válido, verdadeiro quando as horas com medição são pelo menos a fração mínima configurada (90%) das esperadas.

#### Scenario: Mês com falha da estação
- **WHEN** a estação tem medição em 600 das 720 horas de um mês
- **THEN** o mês sai com `horas_validas = 600`, `horas_esperadas = 720` e `mes_valido = falso`, e a chuva soma só as 600 horas

### Requirement: Saída e validações
A saída SHALL ter uma linha por estação × mês de 2008-01 a 2024-12 (2 × 204 = 408), com o `cod_ibge` do município da estação, e o pipeline SHALL parar com erro se houver chave duplicada, chuva negativa ou mês fora do período.

#### Scenario: Tabela completa
- **WHEN** a silver do INMET termina sem erro
- **THEN** `data/silver/inmet_mensal.parquet` tem 408 linhas e cada estação aparece em todos os 204 meses

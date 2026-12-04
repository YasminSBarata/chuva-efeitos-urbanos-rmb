## Purpose

Capturar os dados horários das estações automáticas A201 (Belém) e A202 (Castanhal) do INMET, que servem só para validar a chuva estimada pelo CHIRPS.

## ADDED Requirements

### Requirement: Arquivos anuais do INMET
A bronze SHALL obter, para cada ano de `ANO_INICIO` a `ANO_FIM`, o arquivo de dados históricos que o INMET publica para aquele ano, preservando-o como veio.

#### Scenario: Ano disponível
- **WHEN** a coleta do INMET roda para o período 2008–2024
- **THEN** existe em `data/bronze/inmet/` um arquivo por ano, cada um registrado no manifesto com `dataset=inmet`

### Requirement: Cobertura das estações
A coleta SHALL verificar, em cada arquivo anual, se existem os dados das estações listadas em `ESTACOES_INMET`, e SHALL informar os anos em que alguma estação não aparece, sem tratar isso como erro da coleta.

#### Scenario: Estação ausente em um ano
- **WHEN** um arquivo anual não contém dados da estação A202
- **THEN** a coleta lista esse ano como sem A202 no relatório final e continua os demais anos

### Requirement: Volume das estações de interesse
As colunas `linhas` e `colunas` do manifesto SHALL refletir só os dados das estações de interesse contidos no arquivo, sem as linhas de metadados do cabeçalho do INMET.

#### Scenario: Volume registrado
- **WHEN** o arquivo de 2015 é registrado no manifesto
- **THEN** `linhas` é a soma das linhas de dados de A201 e A202 naquele ano e `colunas` é o número de colunas da tabela horária

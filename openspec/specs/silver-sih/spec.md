# silver-sih Specification

## Purpose
Transformar os arquivos mensais do SIH (AIH Reduzida, Pará) em internações por diarreia e por leptospirose de residentes da RMB, por mês de internação.

## Requirements

### Requirement: Internações por diagnóstico principal
A silver SHALL classificar cada AIH pelo diagnóstico principal: diarreia e gastroenterite (CID A00–A09) e leptospirose (A27), e SHALL manter só residentes dos 7 municípios da RMB, com o código convertido para 7 dígitos.

#### Scenario: Diagnóstico fora do recorte
- **WHEN** uma AIH tem diagnóstico principal J18 (pneumonia)
- **THEN** ela não entra em nenhuma das contagens

### Requirement: Uma internação conta uma vez
Cada internação SHALL ser contada uma única vez, mesmo quando aparece em mais de um arquivo ou tem AIHs de continuação (longa permanência), segundo o critério registrado no registro de decisões.

#### Scenario: AIH repetida
- **WHEN** o mesmo número de AIH aparece em dois arquivos mensais
- **THEN** a internação é contada uma vez

### Requirement: Mês pela data de internação
O mês SHALL ser o da data de internação, usando todos os arquivos coletados (inclusive os da margem de 2025); internações com data fora de 2008–2024 SHALL ser relatadas e descartadas.

#### Scenario: Internação de dezembro processada em janeiro
- **WHEN** uma AIH com internação em 2024-12-20 está no arquivo de 2025-01
- **THEN** ela conta em `2024-12`

### Requirement: Tabela mensal completa
A saída SHALL ter uma linha por município × mês (1.428 linhas), com zero onde não houve internação, e o pipeline SHALL parar com erro se houver chave duplicada ou contagem negativa.

#### Scenario: Contagens separadas
- **WHEN** a silver do SIH termina sem erro
- **THEN** `data/silver/sih_mensal.parquet` tem `diarreia_internacoes` e `lepto_internacoes` para todas as 1.428 linhas

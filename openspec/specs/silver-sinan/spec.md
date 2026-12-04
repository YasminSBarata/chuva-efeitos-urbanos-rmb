# silver-sinan Specification

## Purpose
Transformar os arquivos anuais do SINAN Leptospirose em casos confirmados por município de residência da RMB e mês dos primeiros sintomas.

## Requirements

### Requirement: Casos confirmados de residentes da RMB
A silver SHALL manter só as notificações com classificação final "confirmado" e município de residência entre os 7 da RMB, convertendo o código de 6 dígitos do DATASUS para o código IBGE de 7 dígitos.

#### Scenario: Notificação descartada
- **WHEN** uma notificação tem classificação final "descartado" ou residência fora da RMB
- **THEN** ela não entra na contagem, e o número de notificações removidas em cada filtro é impresso no fim da execução

### Requirement: Mês pelos primeiros sintomas
O mês de cada caso SHALL ser o da data dos primeiros sintomas, não o do arquivo nem o da notificação; casos com data de sintomas ausente ou fora de 2008–2024 SHALL ser contados e relatados, e não entram na tabela.

#### Scenario: Caso notificado no ano seguinte
- **WHEN** um caso tem sintomas em 2016-12-28 e está no arquivo de 2017
- **THEN** ele conta em `2016-12`

### Requirement: Tabela mensal completa
A saída SHALL ter uma linha por município × mês de 2008-01 a 2024-12 (1.632 linhas), com zero onde não houve caso, e o pipeline SHALL parar com erro se houver chave duplicada ou contagem negativa.

#### Scenario: Mês sem caso
- **WHEN** um município não tem nenhum caso confirmado em um mês
- **THEN** a linha existe com `lepto_casos = 0`

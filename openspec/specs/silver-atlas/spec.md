# silver-atlas Specification

## Purpose
Extrair da base nacional do Atlas Digital de Desastres os eventos de desastre hidrológico nos 7 municípios da RMB, com data e danos humanos.

## Requirements

### Requirement: Eventos hidrológicos da RMB
A silver SHALL manter só os registros dos 7 municípios (código IBGE de 7 dígitos) cujo código COBRADE é de inundação, enxurrada ou alagamento, com a lista de códigos fixada na configuração.

#### Scenario: Estiagem descartada
- **WHEN** um registro da RMB é de estiagem
- **THEN** ele não entra na silver

### Requirement: Data do evento e período
Cada evento SHALL ter um `ano_mes` tirado da data do evento (ou da data de registro, quando a do evento faltar, com a origem indicada), e eventos fora de 2008–2024 SHALL ser descartados e relatados.

#### Scenario: Data do evento ausente
- **WHEN** um registro não tem data do evento
- **THEN** o `ano_mes` vem da data de registro e a coluna de origem da data diz isso

### Requirement: Danos humanos e marcação pré-2013
Cada evento SHALL trazer desalojados e desabrigados como inteiros (ausente vira 0, com a contagem relatada) e SHALL ser marcado quando for anterior a 2013, período em que os registros são mais heterogêneos.

#### Scenario: Evento de 2011
- **WHEN** um evento é de 2011
- **THEN** ele sai com `pre_2013 = verdadeiro`

### Requirement: Saída por evento
A saída SHALL ter uma linha por registro (protocolo), sem protocolo duplicado, e o pipeline SHALL parar com erro se aparecer município fora do recorte ou dano humano negativo.

#### Scenario: Protocolo único
- **WHEN** a silver do Atlas termina sem erro
- **THEN** cada protocolo aparece uma vez em `data/silver/atlas_eventos.parquet`

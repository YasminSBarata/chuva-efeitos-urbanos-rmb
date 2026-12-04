# bronze-atlas Specification

## Purpose
Capturar a base de ocorrências do Atlas Digital de Desastres no Brasil (MIDR/S2iD), que alimenta a variável de desastres hidrológicos (alagamento, inundação, enxurrada).

## Requirements

### Requirement: Base do Atlas na bronze
A bronze SHALL guardar em `data/bronze/atlas/` o arquivo da base do Atlas Digital de Desastres como o portal o entrega, cobrindo pelo menos os municípios do Pará no período `ANO_INICIO`–`ANO_FIM`, com uma linha no manifesto com `dataset=atlas`.

#### Scenario: Base registrada
- **WHEN** a coleta do Atlas termina
- **THEN** o arquivo está em `data/bronze/atlas/` com nome e conteúdo originais e o manifesto tem a URL de origem, a data de coleta, o sha256 e o volume

### Requirement: Caminho reexecutável
Se o portal permitir download por URL, a coleta SHALL baixar o arquivo automaticamente. Se não permitir, o repositório SHALL ter uma instrução passo a passo para baixar o arquivo à mão, e a coleta SHALL verificar o arquivo colocado na pasta conferindo o sha256 esperado, informando quando o arquivo falta ou difere.

#### Scenario: Download manual, arquivo ausente
- **WHEN** a coleta do Atlas roda e o arquivo não está em `data/bronze/atlas/`
- **THEN** a coleta mostra o caminho da instrução de download manual e termina com código diferente de zero

#### Scenario: Download manual, arquivo diferente
- **WHEN** o arquivo colocado à mão tem sha256 diferente do esperado
- **THEN** a coleta informa a divergência e não atualiza o manifesto

#### Scenario: Download manual, arquivo correto
- **WHEN** o arquivo colocado à mão tem o sha256 esperado
- **THEN** a coleta registra (ou mantém) a linha no manifesto e termina com código 0

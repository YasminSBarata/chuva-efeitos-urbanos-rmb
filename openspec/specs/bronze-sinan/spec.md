# bronze-sinan Specification

## Purpose
Capturar os arquivos de notificação de leptospirose do SINAN, publicados pelo DATASUS, que alimentam a variável de casos confirmados de leptospirose.

## Requirements

### Requirement: Arquivos anuais de leptospirose
A bronze SHALL obter, para cada ano de `ANO_INICIO` a `ANO_FIM`, o arquivo nacional de notificações de leptospirose do SINAN, no formato original `.dbc`.

#### Scenario: Período completo
- **WHEN** a coleta do SINAN roda para 2008–2024
- **THEN** existe em `data/bronze/sinan/` um `.dbc` por ano, cada um registrado no manifesto com `dataset=sinan`

### Requirement: Origem final ou preliminar registrada
Quando o DATASUS publica um ano só como dado preliminar, a coleta SHALL usar o arquivo preliminar e SHALL registrar no manifesto a URL completa, que deixa visível de qual pasta (final ou preliminar) o arquivo veio.

#### Scenario: Ano ainda preliminar
- **WHEN** o arquivo de 2024 só existe na pasta de dados preliminares
- **THEN** o arquivo é baixado dessa pasta, a URL no manifesto aponta para ela e o relatório final avisa que o ano é preliminar

### Requirement: Volume a partir do arquivo
`linhas` e `colunas` no manifesto SHALL ser lidas do próprio `.dbc`, sem gravar nenhum arquivo convertido na bronze.

#### Scenario: Volume registrado sem conversão
- **WHEN** um `.dbc` do SINAN é registrado
- **THEN** o manifesto traz o número de registros e de colunas do arquivo e a pasta `data/bronze/sinan/` contém só os `.dbc`

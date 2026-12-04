# bronze-sih Specification

## Purpose
Capturar os arquivos mensais de AIH Reduzida do SIH/SUS do Pará, que alimentam a variável de internações por diarreia (A00–A09) e leptospirose (A27).

## Requirements

### Requirement: Arquivos mensais do Pará
A bronze SHALL obter os arquivos mensais de AIH Reduzida do Pará, no formato original `.dbc`, de janeiro de `ANO_INICIO` até dezembro de `ANO_FIM` mais uma margem de meses definida em `config.py`.

#### Scenario: Período com margem
- **WHEN** a coleta do SIH roda com `ANO_FIM=2024` e margem de 6 meses
- **THEN** existem em `data/bronze/sih/` os arquivos de 2008-01 a 2025-06, cada um registrado no manifesto com `dataset=sih`

### Requirement: Margem justificada
A margem de meses após `ANO_FIM` SHALL existir porque o SIH organiza os arquivos pelo mês de processamento, e internações de 2024 podem aparecer em arquivos de 2025. A margem SHALL ser uma constante de `config.py` e a sua escolha SHALL ter uma linha no registro de decisões.

#### Scenario: Margem registrada
- **WHEN** a margem é definida ou alterada
- **THEN** `docs/registro_decisoes.md` tem a hipótese, a verificação e a decisão sobre o tamanho da margem

### Requirement: Mês ainda não publicado
Se um arquivo da margem ainda não foi publicado pelo DATASUS, a coleta SHALL avisar no relatório final e SHALL NOT tratar isso como erro. A falta de um arquivo dentro de `ANO_INICIO`–`ANO_FIM` SHALL ser erro.

#### Scenario: Margem incompleta
- **WHEN** o arquivo de 2025-06 ainda não existe no FTP
- **THEN** a coleta avisa que a margem está incompleta e termina com código 0

#### Scenario: Mês do período faltando
- **WHEN** o arquivo de 2015-03 não pode ser obtido
- **THEN** a coleta termina com código diferente de zero e informa o arquivo faltante

### Requirement: Volume a partir do arquivo
`linhas` e `colunas` no manifesto SHALL ser lidas do próprio `.dbc`, sem gravar nenhum arquivo convertido na bronze.

#### Scenario: Volume registrado sem conversão
- **WHEN** um `.dbc` do SIH é registrado
- **THEN** o manifesto traz o número de AIHs e de colunas do arquivo e a pasta `data/bronze/sih/` contém só os `.dbc`

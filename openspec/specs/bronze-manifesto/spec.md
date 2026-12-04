# bronze-manifesto Specification

## Purpose
Regras comuns a toda a camada bronze: guardar cada arquivo exatamente como a fonte entregou, registrar a origem no manifesto e permitir que alguém de fora reexecute a coleta do zero com um único comando.

## Requirements

### Requirement: Arquivo bruto sem alteração
A bronze SHALL gravar cada arquivo baixado byte a byte como a fonte o entregou, sem converter, renomear colunas ou filtrar linhas (no INMET, o arquivo é o CSV extraído do ZIP, ver `bronze-inmet`). O nome do arquivo SHALL ser o nome original da fonte.

#### Scenario: Arquivo gravado igual ao da fonte
- **WHEN** um coletor baixa um arquivo da fonte
- **THEN** o arquivo em `data/bronze/<dataset>/` tem o mesmo nome e o mesmo sha256 do conteúdo recebido

#### Scenario: Download interrompido
- **WHEN** o download falha ou é interrompido no meio
- **THEN** nenhum arquivo parcial fica com o nome final em `data/bronze/<dataset>/` e nenhuma linha é registrada no manifesto

### Requirement: Organização das pastas
Cada fonte SHALL ter sua própria pasta em `data/bronze/`: `inmet/`, `sinan/`, `sih/` e `atlas/`, ao lado das pastas que já existem (`chirps/` e a da malha).

#### Scenario: Pastas por fonte
- **WHEN** a bronze termina de rodar para as quatro fontes
- **THEN** cada arquivo está em `data/bronze/<dataset>/` e nenhum arquivo de dados fica solto em `data/bronze/`

### Requirement: Registro no manifesto
Cada arquivo gravado na bronze SHALL ter exatamente uma linha em `data/bronze/manifest.csv`, com as colunas `dataset,arquivo,url,data_coleta,formato,sha256,linhas,colunas`. `data_coleta` SHALL estar em ISO 8601 (data e hora, com fuso). `linhas` e `colunas` SHALL ser o volume da tabela de dados do arquivo, sem contar linhas de cabeçalho ou metadados; para um arquivo compactado, SHALL ser o volume somado das tabelas de interesse contidas nele.

#### Scenario: Linha registrada após download
- **WHEN** um arquivo é baixado e gravado com sucesso
- **THEN** o manifesto ganha uma linha com o dataset, o nome do arquivo, a URL de origem, a data e hora da coleta, o formato, o sha256 e o volume

#### Scenario: Sem linhas duplicadas
- **WHEN** um arquivo é baixado de novo à força
- **THEN** a linha antiga daquele `dataset` + `arquivo` é substituída, e o manifesto continua com uma linha por arquivo

### Requirement: Coleta idempotente
Rodar a coleta de novo SHALL pular os arquivos que já estão no disco com o mesmo sha256 do manifesto. Um arquivo cujo sha256 no disco difere do manifesto SHALL ser reportado como erro, sem sobrescrever, a menos que a coleta seja forçada.

#### Scenario: Segunda execução
- **WHEN** a bronze roda duas vezes seguidas sem mudanças na fonte
- **THEN** a segunda execução não baixa nenhum arquivo e o manifesto não muda

#### Scenario: Arquivo corrompido no disco
- **WHEN** um arquivo no disco tem sha256 diferente do registrado no manifesto
- **THEN** a coleta informa o arquivo divergente e termina com erro, sem sobrescrevê-lo

### Requirement: Comando único
A bronze SHALL ser executável a partir da raiz do repositório por um único comando, que roda todas as fontes ou só as fontes indicadas, e que termina com código de saída diferente de zero se algum arquivo esperado não foi obtido.

#### Scenario: Rodar tudo
- **WHEN** o usuário roda o comando da bronze sem argumentos num clone limpo
- **THEN** as quatro fontes são coletadas e o comando termina com código 0

#### Scenario: Rodar uma fonte
- **WHEN** o usuário roda o comando indicando só uma fonte
- **THEN** só os arquivos daquela fonte são baixados

#### Scenario: Falha em uma fonte
- **WHEN** um arquivo esperado não pode ser obtido
- **THEN** o comando informa qual arquivo faltou e termina com código diferente de zero

### Requirement: Recorte vem do config
Os coletores SHALL ler período, municípios e estações só de `src/pipeline/config.py`, sem repetir esses valores no próprio código.

#### Scenario: Mudança de período
- **WHEN** `ANO_FIM` muda em `config.py`
- **THEN** todos os coletores passam a buscar o novo período sem outra alteração no código

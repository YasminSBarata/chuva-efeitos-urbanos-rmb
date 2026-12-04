## Why

O enunciado exige um pipeline "reexecutável do zero, da coleta até a gold", e a camada bronze precisa guardar "arquivos brutos sem alteração, com fonte, data de coleta e formato registrados". Hoje `src/pipeline/bronze/` está vazio e o `data/bronze/manifest.csv` só tem o cabeçalho. Sem a bronze, nenhuma outra camada começa, e a ficha de cada dataset (data de acesso, volume em linhas × colunas) continua incompleta.

Este change cobre a captura de 4 das fontes do projeto: **INMET, SINAN Leptospirose, SIH AIH Reduzida e Atlas Digital de Desastres**.

## What Changes

- Um coletor por fonte em `src/pipeline/bronze/`, cada um baixando o arquivo exatamente como a fonte entrega:
  - **INMET**: ZIP anual de dados históricos (2008–2024), que contém as estações A201 (Belém) e A202 (Castanhal).
  - **SINAN**: `LEPTBR{aa}.dbc` (2008–2024) do FTP do DATASUS.
  - **SIH**: `RDPA{aamm}.dbc` do FTP do DATASUS, de 2008-01 até alguns meses depois de 2024-12 (internações de dezembro chegam em arquivos posteriores).
  - **Atlas**: planilha exportada do Atlas Digital de Desastres; download automático se o site permitir, senão instrução manual documentada com conferência de hash.
- Um registro comum no `data/bronze/manifest.csv`: uma linha por arquivo, com URL, data de coleta, formato, sha256, linhas e colunas.
- Coleta idempotente: rodar de novo não baixa o que já está no disco com o hash do manifesto.
- Um único comando que roda toda a bronze ou só uma fonte.
- Conferência dos 7 códigos IBGE na API de localidades (resolve o `TODO` de `config.py`), feita antes da coleta.
- Linhas novas no `docs/registro_decisoes.md` para cada decisão de coleta, com a hipótese operacional escrita antes.
- Seção "Como reexecutar a bronze" no README.

**Já em `develop`** (PR #1, mesclado nesta branch): bronze e silver do CHIRPS e malha municipal, com `src/pipeline/manifest.py` (hash, download atômico via HTTP, gravação do manifesto). Este change **reaproveita** esse módulo.

**Fora deste change:** população IBGE/SIDRA, silver e gold de INMET, SINAN, SIH e Atlas.

## Capabilities

### New Capabilities
- `bronze-manifesto`: regras comuns a toda a bronze: arquivo intocado, registro no manifesto, idempotência, comando único e organização das pastas.
- `bronze-inmet`: captura dos dados horários das estações A201 e A202 do INMET, 2008–2024.
- `bronze-sinan`: captura dos arquivos de notificação de leptospirose do SINAN, 2008–2024.
- `bronze-sih`: captura dos arquivos de AIH Reduzida do SIH/SUS do Pará, com margem para internações de 2024 processadas depois.
- `bronze-atlas`: captura da base de desastres do Atlas Digital de Desastres no Brasil (MIDR/S2iD).

### Modified Capabilities
_(nenhuma: não há specs existentes em `openspec/specs/`)_

## Impact

- **Código novo:** `src/pipeline/bronze/{inmet,sinan,sih,atlas}.py`, `src/pipeline/bronze/__main__.py`, pequenos testes em `tests/`.
- **Código estendido:** `src/pipeline/manifest.py` (download por FTP e erro em hash divergente).
- **Código alterado:** `src/pipeline/config.py` (constantes de coleta: URLs base, margem do SIH, remoção do `TODO` dos códigos IBGE).
- **Dependências:** nenhuma nova para baixar (`requests` e `ftplib` da biblioteca padrão). Para contar linhas dos `.dbc`, o leitor que já vem com `pysus`. `pytest` entra no `requirements.txt` para os testes.
- **Dados:** cerca de 2 GB em `data/bronze/` (não versionado). Só `data/bronze/manifest.csv` entra no git.
- **Documentação:** `docs/registro_decisoes.md`, `README.md` (como reexecutar), `docs/guia_do_projeto.md` (status da fase 3).
- **Sistemas externos:** portal do INMET, FTP do DATASUS, portal do Atlas Digital (MIDR). Todos públicos, sem login.

## Conformidade com o enunciado

- **De acordo:** "Bronze: arquivos brutos sem alteração, com fonte, data de coleta e formato registrados" → arquivo intocado + manifesto com URL, data e formato. "Reexecutável do zero" → comando único e idempotente. "Para cada dataset, documentem... data de acesso... volume" → `data_coleta`, `linhas` e `colunas` do manifesto alimentam a ficha.
- **Atenção (decisão da equipe):** o enunciado pede hipóteses "formuladas antes de a equipe explorar os dados", e o guia do projeto recomenda escrever pergunta e hipóteses (fase 1) antes de qualquer coleta. Baixar e contar linhas não é explorar, mas a equipe deve evitar abrir os dados até registrar as hipóteses. O agente que implementar não deve resumir o conteúdo dos arquivos.
- **Falta (fora deste change):** população IBGE/SIDRA, sem a qual a bronze não fica completa.

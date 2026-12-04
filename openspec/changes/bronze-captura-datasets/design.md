## Context

Motivação em `proposal.md` (Why). Estado atual:

- `src/pipeline/config.py` já tem período (`ANO_INICIO`, `ANO_FIM`), municípios (`MUNICIPIOS_RMB`, com `TODO` de conferência), estações (`ESTACOES_INMET`) e caminhos (`BRONZE` etc.).
- `src/pipeline/bronze/` tem só `__init__.py`. `data/bronze/manifest.csv` tem só o cabeçalho.
- `requirements.txt` já traz `requests`, `pysus`, `openpyxl`, `pandas`.
- O `.gitignore` já ignora `data/bronze/*` (exceto o manifesto) e `*.dbc`.

Fontes (conferir as URLs na implementação, elas mudam):

| Fonte | Onde | Arquivo |
|---|---|---|
| INMET | `https://portal.inmet.gov.br/uploads/dadoshistoricos/{ano}.zip` | ZIP anual com um CSV por estação (`INMET_N_PA_A201_BELEM_...CSV`): `;`, vírgula decimal, latin-1, 8 linhas de metadados |
| SINAN | `ftp.datasus.gov.br/dissemin/publicos/SINAN/DADOS/FINAIS/` e `.../PRELIM/` | `LEPTBR{aa}.dbc` (ano com 2 dígitos) |
| SIH | `ftp.datasus.gov.br/dissemin/publicos/SIHSUS/200801_/Dados/` | `RDPA{aamm}.dbc` |
| Atlas | `https://atlasdigital.mdr.gov.br/` | Exportação XLSX/CSV (forma de download a investigar) |

## Goals / Non-Goals

**Goals:**
- Código mínimo: um módulo por fonte, um módulo comum para manifesto e hash, um `__main__.py`.
- Tudo reexecutável por quem clonar o repositório, sem passos escondidos.

**Non-Goals:**
- Ler, filtrar ou limpar os dados (silver). A bronze só abre o arquivo para contar linhas e colunas.
- Paralelizar downloads, cache distribuído, retry sofisticado. São ~240 arquivos; um laço sequencial basta.
- CHIRPS, malha municipal e população (changes próprios).

## Decisions

### D1. Estrutura do código
```
src/pipeline/
  manifest.py     # JÁ EXISTE (develop/CHIRPS): sha256, agora(), ler(), ja_coletado(), gravar(), baixar() via HTTP. Estender, não duplicar.
  bronze/
    chirps.py, malha.py   # JÁ EXISTEM
    __main__.py   # python -m src.pipeline.bronze [chirps malha inmet sinan sih atlas] [--force]
    inmet.py      # mesmo padrão do chirps.py: DATASET, PASTA, coleta usando manifest
    sinan.py
    sih.py
    atlas.py
tests/
  test_manifest.py
```
Seguir as convenções do `chirps.py`: `arquivo` no manifesto é o caminho relativo à raiz (`manifest.caminho_relativo`), `data_coleta` vem de `manifest.agora()` (fuso America/Belem), cada módulo também roda sozinho (`python -m src.pipeline.bronze.sinan`).
Cada módulo de fonte expõe uma função de coleta chamada pelo `__main__`. O `__main__` chama as fontes pedidas, junta avisos e erros, imprime o relatório final e sai com código ≠ 0 se houver erro.

Imports relativos dentro do pacote (`from ..config import BRONZE`), para o comando funcionar da raiz sem instalar nada: `python -m src.pipeline.bronze`.
*Alternativa descartada:* `pyproject.toml` + `pip install -e .`: mais um passo para quem reexecuta, sem ganho para um projeto deste tamanho.

### D2. FTP do DATASUS com `ftplib` (biblioteca padrão), não com PySUS
O PySUS baixa o `.dbc` e converte para Parquet no cache dele; o arquivo bruto não fica na bronze no formato original. `ftplib` baixa o `.dbc` intacto direto para `data/bronze/<dataset>/`.
O leitor de `.dbc` que vem com o PySUS (`pyreaddbc`) é usado só para contar linhas e colunas, em memória, e de novo na silver.
*Alternativa descartada:* PySUS para baixar: arquivo final não é o bruto da fonte, o que fere "arquivos brutos sem alteração".

### D3. INMET: guardar o ZIP anual inteiro
O arquivo que a fonte entrega é o ZIP. Guardá-lo inteiro é a leitura mais literal de "sem alteração"; a silver lê os CSVs de A201/A202 direto do ZIP (`zipfile`), sem extrair para a bronze. O volume no manifesto soma só as linhas de dados das estações de interesse (sem as 8 linhas de metadados).
*Custo:* ~17 ZIPs grandes no disco (não versionados).
*Alternativa descartada:* extrair só os CSVs de A201/A202 e apagar o ZIP: economiza disco, mas o arquivo guardado deixa de ser o que a fonte publicou e o hash não confere com o original. 🗳️ **Decisão da equipe:** confirmar esta escolha e registrá-la no registro de decisões.

### D4. SIH: margem de 6 meses depois de `ANO_FIM`
Os arquivos `RDPA{aamm}` são organizados pelo mês de processamento, e a silver agrega por `DT_INTER`. Internações de fim de 2024 podem chegar em arquivos de 2025. Constante nova em `config.py`: `SIH_MESES_MARGEM = 6`.
Internações de 2007 que aparecem em arquivos de 2008 ficam de fora na silver (filtro por `DT_INTER`), sem baixar arquivos anteriores (outra estrutura de pasta no FTP, antes de 2008).
*Hipótese operacional a registrar antes:* "acreditamos que 6 meses capturam quase todas as AIHs de dezembro de 2024, porque o prazo de apresentação de AIH é curto". *Verificação:* na silver, contar quantas AIHs com `DT_INTER` em 2024 vêm de cada arquivo de 2025. 🗳️ **Decisão da equipe:** o tamanho da margem.

### D5. SINAN: final primeiro, preliminar se faltar
Para cada ano, tentar `FINAIS/LEPTBR{aa}.dbc`; se não existir, `PRELIM/LEPTBR{aa}.dbc` e avisar no relatório. A URL completa no manifesto mostra a origem.
Consequência: quando o DATASUS consolidar o ano, o hash muda. A coleta forçada (`--force`) atualiza a linha; o registro de decisões anota que aquele ano era preliminar.

### D6. Atlas: investigar antes de codificar
O Atlas é um painel web; não se sabe se há URL estável para a base completa. A primeira task é uma investigação curta (aba de rede do navegador, botões de exportação, dados abertos do MIDR/S2iD em dados.gov.br).
- Se houver URL direta: baixar com `requests`, como as outras fontes.
- Se não houver: `docs/coleta_atlas.md` com o passo a passo (filtros usados, botão, nome do arquivo), e `atlas.py` só confere o arquivo colocado em `data/bronze/atlas/`. O hash esperado é o do manifesto versionado: na primeira coleta manual a linha é criada; nas seguintes, o arquivo precisa bater.
🗳️ **Decisão da equipe:** se o download for manual, aceitar essa forma de reexecução e registrá-la.

### D7. Manifesto: reaproveitar `src/pipeline/manifest.py`
O módulo do CHIRPS já faz gravação atômica (`.part`), substituição de linha ordenada e `data_coleta` com fuso. Só faltam duas coisas, que entram nele (sem módulo novo):
- `baixar_ftp(pasta, nome, destino)`: mesmo esquema `.part` → nome final, com `ftplib`, para SINAN e SIH.
- Erro em hash divergente: hoje `ja_coletado()` devolve `False` e o arquivo seria baixado de novo por cima. A spec pede erro sem sobrescrever (exceto com `--force`). Adicionar a checagem sem mudar o comportamento do `chirps.py` em execução normal (arquivos íntegros).
- Volume: CSV do INMET contado com `pandas.read_csv(skiprows=8, sep=";", encoding="latin-1")`; `.dbc` com o leitor do PySUS; planilha do Atlas com `pandas.read_excel`/`read_csv`.

### D8. Testes
`tests/test_manifest.py` com `pytest`, sem rede: hash, gravação atômica (arquivo `.part` não vira final se der erro), substituição de linha sem duplicar, pular arquivo já coletado e erro em hash divergente. Os coletores de rede são verificados rodando o comando de verdade (tasks de verificação).

## Risks / Trade-offs

- [URLs mudam ou o FTP do DATASUS fica fora do ar] → URLs base como constantes em `config.py`; a coleta é idempotente, basta rodar de novo.
- [SINAN 2024 ainda preliminar] → aviso no relatório e origem visível na URL; anotar no registro de decisões e na ficha do dataset.
- [Atlas sem download automático] → instrução manual + conferência de hash (D6); a reexecução depende de um passo humano, registrado e justificado.
- [Estação A202 sem dados em alguns anos] → a coleta só informa; o tratamento é da silver/gold (validação do CHIRPS).
- [Contar linhas exige abrir os arquivos antes das hipóteses] → a bronze conta e não mostra conteúdo; o agente não resume valores (ver Conformidade no `proposal.md`).
- [Disco: ~2 GB] → aceitável; `data/` não é versionado.

## Migration Plan

Não há nada para migrar. Rollback: apagar `data/bronze/<dataset>/` e as linhas correspondentes do manifesto.

## Open Questions

- **Respondido (task 6.1):** download **automático** por URL direta, listada em `https://atlasdigital.mdr.gov.br/paginas/downloads.xhtml`: `/arquivos/2026/BD_Atlas_1991_2025_v1.1_2026.08.06_Consolidado.csv` (base do Brasil inteiro, 1991–2025; há também XLSX). Sem passo manual; `docs/coleta_atlas.md` não é necessário.
- Se o leitor de `.dbc` do PySUS funciona no Windows sem compilação extra: verificar na task de ambiente; se falhar, `pyreaddbc` direto.

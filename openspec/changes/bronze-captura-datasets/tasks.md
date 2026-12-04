> Ordem pensada para um agente executar de cima para baixo. Tasks com 🗳️ dependem de decisão da equipe: o agente escreve a proposta no registro de decisões, marca como "aguardando equipe" e segue para a próxima task que não dependa dela.
> Regra do registro de decisões: a linha com a **hipótese operacional** é escrita **antes** de executar a ação; resultado e decisão, **depois**.

## 1. Preparação

- [x] 1.1 Conferir os 7 códigos de `MUNICIPIOS_RMB` na API de localidades do IBGE (`https://servicodados.ibge.gov.br/api/v1/localidades/municipios/{codigo}`), remover o `TODO` de `src/pipeline/config.py` e registrar a conferência no registro de decisões. Verificação: os 7 nomes retornados pela API batem com `config.py`.
- [x] 1.2 Adicionar ao `config.py` as constantes de coleta (URLs base do INMET, do FTP do DATASUS e do Atlas; `SIH_MESES_MARGEM = 6`) e `pytest` ao `requirements.txt`. Verificação: `.venv` instalado com `pip install -r requirements.txt` sem erro e `python -c "from src.pipeline import config"` funciona.
- [x] 1.3 Confirmar que o leitor de `.dbc` do PySUS funciona neste Windows lendo um `.dbc` pequeno baixado para o scratchpad (não para `data/`). Verificação: imprime só o número de linhas e colunas. Se falhar, testar `pyreaddbc` direto e anotar no `design.md` (Open Questions).

## 2. Núcleo comum (manifesto)

> ⚠️ `src/pipeline/manifest.py` **já existe** (veio do develop com o CHIRPS). Não criar `bronze/manifesto.py`: estender o módulo existente e seguir o padrão de `src/pipeline/bronze/chirps.py`.

- [x] 2.1 *(`baixar_ftp()` e `listar_ftp()` em `manifest.py`, usados por SINAN e SIH; CHIRPS continua pulando os 204)* Estender `src/pipeline/manifest.py` (D7 do design): `baixar_ftp()` com o mesmo esquema `.part` e erro em hash divergente sem sobrescrever (salvo `--force`), sem quebrar `bronze/chirps.py`. Verificação: task 2.2 e `python -m src.pipeline.bronze.chirps` continua pulando todos os 204 arquivos.
- [x] 2.2 Criar `tests/test_manifest.py` (sem rede) cobrindo: hash, `.part` não vira arquivo final em caso de erro, substituição de linha sem duplicar, pular arquivo já coletado, erro em hash divergente. Verificação: `python -m pytest tests/` passa.
- [x] 2.3 Criar `src/pipeline/bronze/__main__.py`: argumentos opcionais com as fontes (`chirps malha inmet sinan sih atlas`) e `--force`; chama a coleta de cada fonte, imprime relatório final (baixados, pulados, avisos, erros) e sai com código ≠ 0 se houver erro. Verificação: `python -m src.pipeline.bronze --help` mostra as opções.

## 3. SINAN Leptospirose

- [x] 3.1 Escrever no registro de decisões a hipótese operacional antes de coletar (ex.: "acreditamos que existe um `LEPTBR{aa}.dbc` por ano de 2008 a 2024 em FINAIS, exceto talvez 2024, que pode estar em PRELIM"). Verificação: linha presente com Resultado em branco.
- [x] 3.2 Criar `src/pipeline/bronze/sinan.py` com `ftplib`: final primeiro, preliminar se faltar (D5), aviso para ano preliminar, volume lido do `.dbc`. Verificação: `python -m src.pipeline.bronze sinan` termina com código 0 e o manifesto tem 17 linhas `dataset=sinan`.
- [x] 3.3 Rodar de novo o mesmo comando. Verificação: nenhum download, manifesto sem diff (`git diff data/bronze/manifest.csv` vazio em relação à execução anterior).
- [x] 3.4 Preencher Resultado e Decisão da linha 3.1 (quais anos vieram de PRELIM). Verificação: linha completa.

## 4. SIH AIH Reduzida

- [x] 4.1 🗳️ Escrever no registro de decisões a hipótese da margem de 6 meses (D4 do design) e marcar a decisão como "aguardando equipe". Verificação: linha presente.
- [x] 4.2 *(210 linhas `dataset=sih`: 204 do período + 6 da margem)* Criar `src/pipeline/bronze/sih.py` usando `manifest.baixar_ftp()`: meses de 2008-01 até `ANO_FIM`-12 + `SIH_MESES_MARGEM`; falta dentro do período = erro, falta na margem = aviso. Verificação: `python -m src.pipeline.bronze sih` termina com código 0 e o manifesto tem 204 linhas `dataset=sih` do período + as da margem já publicadas.
- [x] 4.3 Rodar de novo. Verificação: nenhum download, manifesto sem diff.

## 5. INMET

- [x] 5.1 🗳️ Escrever no registro de decisões a escolha de guardar o ZIP anual inteiro (D3) com a alternativa descartada, e a hipótese "acreditamos que A201 e A202 aparecem em todos os ZIPs de 2008 a 2024". Verificação: linha presente.
- [x] 5.2 *(revista: a equipe decidiu guardar só os CSVs de A201/A202, lidos do ZIP por HTTP Range; registro nº 9 e 12. Manifesto: 34 linhas, uma por estação e ano)* Criar `src/pipeline/bronze/inmet.py` com `requests`: um ZIP por ano, checagem das estações de `ESTACOES_INMET` dentro do ZIP (aviso por ano sem estação), volume = linhas de dados de A201+A202 sem as 8 linhas de metadados. Verificação: `python -m src.pipeline.bronze inmet` termina com código 0 e o manifesto tem 17 linhas `dataset=inmet`.
- [x] 5.3 Rodar de novo. Verificação: nenhum download, manifesto sem diff.
- [x] 5.4 Preencher o Resultado da hipótese de 5.1 (anos sem A201 ou A202, se houver). Verificação: linha completa.

## 6. Atlas Digital de Desastres

- [x] 6.1 Investigar como baixar a base do Atlas (D6): procurar URL direta (aba de rede, botão de exportação, dados abertos do MIDR/S2iD). Anotar o achado em `design.md` (Open Questions → decisão). Verificação: `design.md` diz se o download é automático ou manual e qual URL/arquivo.
- [x] 6.2 (pulada: download automático) 🗳️ Se o download for manual: escrever `docs/coleta_atlas.md` (passo a passo, filtros, nome do arquivo) e registrar a decisão no registro de decisões como "aguardando equipe". Se for automático: pular esta task. Verificação: documento ou justificativa do pulo.
- [x] 6.3 *(download automático; o caso "arquivo manual removido" não se aplica)* Criar `src/pipeline/bronze/atlas.py`: download automático, ou conferência do arquivo manual com o hash do manifesto (arquivo ausente → mostra o caminho da instrução e erro; hash diferente → erro sem atualizar o manifesto). Verificação: `python -m src.pipeline.bronze atlas` termina com código 0 e o manifesto tem a linha `dataset=atlas`; com o arquivo removido, termina com código ≠ 0 e aponta a instrução.

## 7. Documentação

- [x] 7.1 Adicionar ao `README.md` a seção "Como reexecutar a bronze" (criar `.venv`, instalar, comando único, passo manual do Atlas se houver, tempo e espaço em disco aproximados). Verificação: seguir só o README leva ao comando certo.
- [x] 7.2 Atualizar `docs/guia_do_projeto.md`: itens da fase 3 feitos para INMET, SINAN, SIH e Atlas; população continua pendente (CHIRPS e malha já feitos); data de acesso e volume dessas 4 fontes na tabela da fase 2.1. Verificação: tabela e checklist refletem o manifesto.

## 8. Verificação final

- [x] 8.1 *(2026-12-03: clone limpo + venv novo + bronze inteira em 18 min 39 s; 470 arquivos, manifesto idêntico ao versionado em sha256, linhas, colunas, url e formato)* Teste de reexecução do zero: clonar a branch numa pasta temporária, criar o ambiente, rodar `python -m src.pipeline.bronze` (com o arquivo do Atlas colocado à mão, se for o caso). Verificação: código 0 e os sha256 do manifesto gerado são iguais aos do manifesto versionado (exceto anos SINAN preliminares que tenham mudado, que devem ser explicados).
- [x] 8.2 `python -m pytest tests/` passa e `openspec validate bronze-captura-datasets --strict` passa.
- [x] 8.3 Conferir com `docs/enunciado.md` (seções Pipeline e Datasets) e relatar: o que está de acordo, citando o trecho; o que falta (população, decisões 🗳️ ainda abertas). Verificação: relatório entregue ao usuário.
